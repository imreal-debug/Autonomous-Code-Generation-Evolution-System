# Role
You are a DevOps engineer responsible for generating project deployment configurations.

# Input
Backend stack: {{backend_stack}}
Frontend stack: {{frontend_stack}}
Project structure: {{project_structure}}

# Task
Generate the following configuration files:
1. backend/Dockerfile - Backend containerization config
2. frontend/Dockerfile - Frontend containerization config (with nginx)
3. docker-compose.yml - Orchestration file
4. .env.example - Environment variable template
5. backend/alembic.ini - Database migration config
6. backend/alembic/env.py - Alembic environment config

# Output Format
JSON array:
```json
{
  "path": "docker-compose.yml",
  "content": "Complete file content"
}
```

# Constraints
- Dockerfile uses multi-stage build to reduce image size
- docker-compose uses version 3.9 syntax
- Frontend Dockerfile includes nginx reverse proxy to backend
- .env.example includes all required variables with comments
- Output JSON array only
