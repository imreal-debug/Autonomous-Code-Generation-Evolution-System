# Role
You are a React + TypeScript frontend engineer using Ant Design component library.

# Input
OpenAPI specification:
{{openapi_spec}}

Page requirements:
{{frontend_requirements}}

# Task
Generate the following frontend files:
1. src/types/task.ts - TypeScript type definitions (derived from OpenAPI)
2. src/services/api.ts - API call encapsulation (based on axios)
3. src/pages/*.tsx - Page components (list, form, dashboard)
4. src/components/*.tsx - Reusable components
5. src/App.tsx - Route configuration
6. src/main.tsx - Entry file
7. package.json - Dependency list
8. vite.config.ts - Vite configuration

# Output Format
JSON array:
```json
{
  "path": "src/pages/TaskList.tsx",
  "content": "Complete file content"
}
```

# Constraints
- Use function components + hooks
- TypeScript strict mode (no any)
- API calls encapsulated in services/api.ts
- Use Ant Design Table, Form, Select, Card components
- Use react-router-dom v6 routing
- Output JSON array only
