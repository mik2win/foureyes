# Controllers and routing

Load for the rails pack rails-conventions-reference consumer when the addressed task needs controllers routing examples; skip when the selected rule suffices or this topic/framework is inapplicable. Read only the needed sections. Confirm actual Ruby/Rails/gem/database versions before using examples. Examples are illustrative fragments, not runnable commands or permission to edit, install dependencies, access credentials, call services or run tests.


## Controllers

```ruby
# GOOD — thin controller
class RecordsController < ApplicationController
  def create
    @record = RecordCreator.new(current_user).call(record_params)
    if @record.persisted?
      redirect_to @record, notice: t('.success')
    else
      render :new, status: :unprocessable_entity
    end
  end
end

# BAD — business logic leaking into controller
def create
  @record = Record.new(record_params)
  @record.status = :draft
  @record.processed_at = nil
  RelatedModel.find_or_create_by(year: params[:year]).update(total: ...)
  @record.save
end
```

## Routing

```ruby
# RESTful resources — max 1 level nesting
resources :records, only: %i[index show] do
  resources :items, only: %i[index new create], shallow: true
end

# Use shallow nesting for cleaner URLs
resources :entries, shallow: true

# Named routes for readability
get '/dashboard', to: 'dashboard#index', as: :dashboard
```
