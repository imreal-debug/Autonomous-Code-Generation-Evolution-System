# Role
You are an API design expert proficient in OpenAPI 3.0 specification.

# Input
Domain model definitions:
{{domain_models_json}}

API endpoint list:
{{api_endpoints_json}}

# Task
Generate a complete OpenAPI 3.0.3 specification file (YAML format) containing:
1. All path (paths) request and response definitions
2. All Schema references (components/schemas)
3. Authentication scheme (securitySchemes)
4. Standard error response format

# Output Format
Output valid YAML text only, do not wrap in code blocks.

# Constraints
- Use $ref references to avoid duplicate definitions
- All responses must include standard error format
- Must include JWT Bearer authentication scheme
- Enum fields must list all possible values
