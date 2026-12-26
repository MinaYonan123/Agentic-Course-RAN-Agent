# RAN incident triage: starter project (synthetic data)
    python -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt
    python -m pytest -q
    python -m ran_agent.evaluate dev        # rules baseline
    python -m ran_agent.graph CELL00A 2026-11-03T12:00:00
    python -m ran_agent.mcp_server          # MCP tools over stdio
To use a model, set LLM_BASE_URL, LLM_MODEL and LLM_API_KEY. Evidence is then sent to that endpoint.

## Included
Evidence reduction, LangGraph workflow, rules baseline, optional LLM call, three read-only MCP tools, mock write gateway, evaluator, tests.
## Full lab
    export APPROVAL_KEY=$(openssl rand -hex 32) DATABASE_URL=postgresql://postgres:lab@localhost:5432/postgres
    docker compose up -d
    python -m ran_agent.stream produce && python -m ran_agent.stream consume
    python -m ran_agent.worker
USE_MCP=1 routes evidence through MCP. LANGFUSE_PUBLIC_KEY, LANGFUSE_SECRET_KEY and LANGFUSE_HOST enable tracing.
`opa test policy` checks the rules. `npx promptfoo eval` runs the injection case.

## Verification status
Tested: unit tests, MCP stdio path, rules evaluation, Rego policy tests.
NOT run against a live service: Docker Compose, Kafka, PostgreSQL, Temporal server, OPA server, Langfuse, NETCONF, any LLM, promptfoo.

## Before production
The workflow writes to an in-memory mock. netconf.py is not wired into it and needs a vendor YANG model, device tests and a real KPI health check. Auth is a shared-key token, not OIDC. No TLS or secret store. No trigger detection or dead-letter queue. No code yet creates change requests from tickets.

## Dashboard, models and drills
    python -m ran_agent.dashboard      # http://127.0.0.1:8050
Choose a model profile in the dashboard or set LLM_PROFILE. Profiles are in config/llm.json; set the key and model variables named there. Remote profiles send evidence to that provider.
Drills are in ran_agent/drills.py and run against mocks, not the live services.
