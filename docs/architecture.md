# Architecture

SQL Cortex uses a typed `StateGraph`. Each node receives the shared
`ReviewState` and returns only its own structured result. The compiled workflow
streams updates in this order:

`START → validation → security → optimization → formatting → report → END`

All LLM outputs are constrained by Pydantic models through LangChain's
`with_structured_output`. The validation and formatting nodes also use SQLGlot,
so parsing and basic dialect normalization do not depend solely on model output.

## Adding an agent

1. Define its result model in `models/schemas.py` and add it to `ReviewState`.
2. Add its prompt under `prompts/`.
3. Implement a node under `agents/`.
4. Register the node and edges in `graph/workflow.py`.
5. Add its output surface in `app.py` and report renderer if required.

## Operational notes

- The service does not execute SQL or connect to customer databases.
- Provider credentials are loaded from environment variables and never logged.
- Use a secret manager instead of `.env` in hosted production environments.
- Add authentication, request limits, audit logging, and provider observability
  at the deployment boundary.
- LLM rewrites require database-specific testing before production use.

