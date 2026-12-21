"""Bounded shell request inspection; no expansion, execution or source-file reads."""

from dataclasses import dataclass, field
import re
import shlex


MAX_INPUT = 65536
MAX_DEPTH = 8


@dataclass
class Invocation:
    argv: list
    stdin: str = ""
    generated_input: bool = False
    redirects: list = field(default_factory=list)


def heredoc_headers(line, quote):
    """Track shell quoting across physical lines without interpreting argument data."""
    pending, index = [], 0
    while index < len(line):
        char = line[index]
        if char == "\\" and quote != "'":
            index += 2
            continue
        if char in {"'", '"'} and quote in {None, char}:
            quote = None if quote else char
            index += 1
            continue
        if not quote and char == "#" and (index == 0 or line[index - 1].isspace()):
            break
        if not quote and line.startswith("<<", index) and not line.startswith("<<<", index):
            end = index + 2
            strip_tabs = end < len(line) and line[end] == "-"
            end += int(strip_tabs)
            while end < len(line) and line[end] in " \t":
                end += 1
            match = re.match(r"(['\"]?)([A-Za-z_][A-Za-z_0-9]*)\1", line[end:])
            if not match:
                raise ValueError("unsupported heredoc delimiter")
            end += match.end()
            if end < len(line) and not (line[end].isspace() or line[end] in ";&|()<>"):
                raise ValueError("unsupported heredoc delimiter")
            pending.append((match[2], strip_tabs, bool(match[1])))
            index = end
            continue
        index += 1
    return pending, quote


def split_heredocs(text):
    """Separate heredoc stdin while retaining multiline quoted shell arguments."""
    if len(text.encode("utf-8")) > MAX_INPUT:
        raise ValueError("shell inspection budget")
    lines = text.splitlines(keepends=True)
    commands, bodies, index, quote = [], {}, 0, None
    while index < len(lines):
        line = lines[index]
        index += 1
        pending, quote = heredoc_headers(line, quote)
        commands.append(line)
        for delimiter, strip_tabs, quoted in pending:
            body = []
            while index < len(lines):
                current = lines[index]
                index += 1
                compared = current.lstrip("\t") if strip_tabs else current
                if compared.rstrip("\r\n") == delimiter:
                    break
                body.append(current)
            else:
                raise ValueError("unterminated heredoc")
            if delimiter in bodies:
                raise ValueError("duplicate heredoc delimiter")
            bodies[delimiter] = ("".join(body), quoted)
    if quote:
        raise ValueError("No closing quotation")
    return "".join(commands), bodies

def substitutions(text, depth=0):
    """Find executable substitutions while preserving single-quoted literal data."""
    if depth > MAX_DEPTH:
        raise ValueError("shell nesting budget")
    quote, index = None, 0
    while index < len(text):
        char = text[index]
        if char == "\\" and quote != "'":
            index += 2
            continue
        if char in {"'", '"'} and quote in {None, char}:
            quote = None if quote else char
            index += 1
            continue
        if quote != "'" and (any(text.startswith(prefix, index) for prefix in ("$(", "<(", ">(")) or char == "`"):
            backtick = char == "`"
            start = index + (1 if backtick else 2)
            end, level, inner_quote = start, 1, None
            while end < len(text):
                value = text[end]
                if value == "\\":
                    end += 2
                    continue
                if backtick and value == "`":
                    break
                if not backtick:
                    if value in {"'", '"'} and inner_quote in {None, value}:
                        inner_quote = None if inner_quote else value
                    elif not inner_quote and value == "(":
                        level += 1
                    elif not inner_quote and value == ")":
                        level -= 1
                        if level == 0:
                            break
                end += 1
            if end == len(text):
                raise ValueError("unterminated command substitution")
            yield text[start:end]
            index = end + 1
            continue
        index += 1


def expanded_variables(text):
    """Names only; single quotes and escaped dollars do not expand variables."""
    quote, index = None, 0
    while index < len(text):
        char = text[index]
        if char == "\\" and quote != "'":
            index += 2
            continue
        if char in {"'", '"'} and quote in {None, char}:
            quote = None if quote else char
        if char == "$" and quote != "'":
            match = re.match(r"\$\{?([A-Za-z_]\w*)", text[index:])
            if match:
                yield match[1]
        index += 1


def invocations(text, depth=0):
    """Yield command argv and stdin; unsupported executable input fails closed."""
    if len(text.encode("utf-8")) > MAX_INPUT or depth > MAX_DEPTH:
        raise ValueError("shell inspection budget")
    code, bodies = split_heredocs(text)
    for nested in substitutions(code):
        yield from invocations(nested, depth + 1)
    for body, quoted in bodies.values():
        if not quoted:
            # Quotes inside an unquoted heredoc do not protect substitutions.
            for nested in substitutions(body.replace("'", "")):
                yield from invocations(nested, depth + 1)
    lexer = shlex.shlex(code, posix=True, punctuation_chars=";&|()<>\n")
    lexer.whitespace = " \t\r"
    lexer.whitespace_split = True
    words = list(lexer)
    if any(words[i:i + 3] == [":", "()", "{"] for i in range(len(words) - 2)):
        raise ValueError("fork bomb definition")
    argv, stdin, piped, redirects, index = [], "", False, [], 0
    while index <= len(words):
        word = words[index] if index < len(words) else "\n"
        if word in {"<<", "<<-"}:
            index += 1
            stdin = bodies[words[index]][0]
        elif word and all(c in ";&|()\n" for c in word):
            if argv:
                yield Invocation(argv, stdin, piped, redirects)
            argv, stdin, piped, redirects = [], "", "|" in word, []
        elif word == "<<<":
            index += 1
            piped = True
        elif word in {">", ">>", "<", "2>", "2>>", "&>"}:
            index += 1
            if index >= len(words):
                raise ValueError("missing redirect target")
            redirects.append((word, words[index]))
            if word == "<":
                # Do not open an input file to speculate about its executable contents.
                piped = True
        else:
            argv.append(word)
        index += 1


def unwrap(argv):
    """Remove known process wrappers; never treat ordinary data arguments as commands."""
    words = list(argv)
    while words:
        name = words[0].rsplit("/", 1)[-1]
        if re.fullmatch(r"[A-Za-z_]\w*=.*", words[0], re.S):
            words.pop(0)
        elif name in {"command", "builtin", "exec", "nohup"}:
            words.pop(0)
            while words and words[0].startswith("-"):
                words.pop(0)
        elif name == "env":
            tail = words[1:]
            while tail:
                if tail[0] in {"-u", "--unset", "-C", "--chdir"}:
                    tail = tail[2:]
                elif tail[0].startswith("-") or re.match(r"[A-Za-z_]\w*=", tail[0]):
                    tail.pop(0)
                else:
                    break
            if not tail:
                return words
            words = tail
        elif name in {"timeout", "gtimeout", "nice"}:
            words = words[1:]
            while words and words[0].startswith("-"):
                option = words.pop(0)
                if option in {"-n", "-s", "--signal", "-k", "--kill-after"} and words:
                    words.pop(0)
            if name != "nice" and words:
                words.pop(0)
        elif name == "bundle" and len(words) > 1 and words[1] == "exec":
            words = words[2:]
        elif name == "uv" and "run" in words:
            words = words[words.index("run") + 1:]
            while words and words[0].startswith("-"):
                option = words.pop(0)
                if option in {"--project", "--directory", "--with", "--python"} and words:
                    words.pop(0)
        else:
            return words
    return words
