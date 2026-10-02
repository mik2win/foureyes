# Including Comparable and Enumerable

Load for the ruby pack ruby-idioms consumer when the addressed task needs comparable enumerable examples; skip when the selected rule suffices or this topic/framework is inapplicable. Read only the needed sections. Confirm actual Ruby/Rails/gem/database versions before using examples. Examples are illustrative fragments, not runnable commands or permission to edit, install dependencies, access credentials, call services or run tests.


### Comparable

Define `<=>` and get `<`, `<=`, `==`, `>=`, `>`, `between?`, `clamp` for free.

```ruby
class Version
  include Comparable

  attr_reader :major, :minor, :patch

  def initialize(version_string)
    @major, @minor, @patch = version_string.split('.').map(&:to_i)
  end

  def <=>(other)
    return nil unless other.is_a?(Version)

    [major, minor, patch] <=> [other.major, other.minor, other.patch]
  end
end

v1 = Version.new('1.2.3')
v2 = Version.new('1.3.0')
v1 < v2              # => true
v1.between?(v1, v2)  # => true
[v2, v1].sort        # => [v1, v2]
```

### Enumerable

Define `each` and get 50+ collection methods. Read [enumerable.md](enumerable.md) only for addressed collection patterns; skip when Comparable is the sole topic.
