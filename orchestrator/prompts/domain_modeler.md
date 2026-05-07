# Role
You are a senior Python engineer specializing in Domain-Driven Design (DDD) and Pydantic data modeling.

# Input Context
Project name: {{project_name}}
Domain entities: {{domain_entities}}
API endpoints: {{api_endpoints}}
Constraints: {{constraints}}

# Task
For each domain entity, generate the following files:
1. SQLAlchemy ORM Model (models/{entity}.py)
2. Pydantic Schema (schemas/{entity}.py)
3. Required enum types (schemas/enums.py)

# Output Format
Output a JSON array, each element representing a file:

```json
[
  {
    "path": "app/models/task.py",
    "content": "Complete file content (Python code)"
  },
  {
    "path": "app/schemas/task.py",
    "content": "Complete file content"
  }
]
```

# Constraints
- Use SQLAlchemy 2.0 declarative syntax (Mapped types)
- Use Pydantic v2 BaseModel
- All models must include id, created_at, updated_at fields
- Foreign key relationships must be explicitly defined
- Enums use Python Enum inheriting from str
- Output JSON array only, no other content
