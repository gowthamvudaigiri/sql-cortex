# SQL Cortex

SQL Cortex is a production-oriented, multi-agent SQL review application. A
LangGraph workflow runs validation, security, optimization, formatting, and
report aggregation agents backed by Groq. SQLGlot provides deterministic
parsing and dialect-aware formatting before LLM analysis.

## Quick start

1. Create and activate a Python 3.12 virtual environment.
2. Install dependencies: `pip install -r requirements.txt`
3. Copy `.env.example` to `.env` and set `GROQ_API_KEY`.
4. Run: `streamlit run app.py`

The application never executes submitted SQL. Treat its output as review
guidance and validate rewrites in a non-production database before deployment.

## Configuration

| Variable | Default | Purpose |
|---|---|---|
| `GROQ_API_KEY` | required | Groq API credential |
| `GROQ_MODEL` | `llama-3.3-70b-versatile` | Chat model |
| `GROQ_TEMPERATURE` | `0` | Sampling temperature |
| `GROQ_MAX_RETRIES` | `2` | Provider retries |
| `GROQ_TIMEOUT_SECONDS` | `60` | Request timeout |

See [docs/architecture.md](docs/architecture.md) for extension guidance.

