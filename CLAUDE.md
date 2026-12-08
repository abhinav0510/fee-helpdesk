# fee-helpdesk: instructions for AI coding agents

Student Fee & Admission Helpdesk, a learning proof of concept. A student asks about
fees (SQL data) and rules (documents); a LangGraph workflow routes the question to a
Fee Agent (MCP tools over SQLite) and/or a Rules Agent (RAG over Chroma).

## Stack

Python 3.12, SQLite, MCP (FastMCP), Chroma, LangChain, LangGraph, Gemini, FastAPI,
PyJWT, LangSmith, DeepEval, pytest, ruff.

## Folder layout

```
data/docs/     4 text documents (rules, policies)
db/            seed.py, queries.py, college.db (generated, not committed)
mcp_server/    fee_server.py
rag/           ingest.py, retriever.py, chroma_db/ (generated, not committed)
guardrails/    input_guard.py, output_guard.py
graph/         state.py, nodes.py, build_graph.py
gateway/       app.py (FastAPI, JWT, request limit)
evals/         dataset.json, pytest checks, DeepEval tests
tests/         unit tests, added phase by phase
llm.py         shared Gemini model with rate limiter
```

## Commands

```bash
source .venv/bin/activate          # activate the virtual environment
pip install -r requirements.txt    # install dependencies
ruff check . && ruff format .      # lint and format
pytest                             # run all tests
```

## Coding style

- Keep code very simple: plain functions, no classes (except TypedDicts / Pydantic
  models a library requires), short comments, no extra features.
- One phase at a time. Only create the files the current task names.
- Do not edit files from earlier phases. If one must change, say why first and make
  the smallest change.
- Library APIs change often (LangChain, LangGraph, DeepEval, MCP). Check the installed
  version and current docs before writing code against them.

## Hard rules

- Never read, edit or print `.env`. Add new variable names to `.env.example` only,
  with empty or placeholder values.
- Never hard-code API keys, secrets or passwords.
- SQL: parameterized queries only. Never build SQL with string formatting.
- PII: names, emails and phone numbers must be masked before they reach the LLM or
  LangSmith traces. Student IDs (S101 style) are internal keys and are NOT masked.
- The gateway takes `student_id` from the JWT only, never from the request body.
- Before saying a task is done: run `ruff check .` and the full `pytest` suite and
  show the result.
- At the end of a task, list every file created or changed.

## Git

- Branches: `release` (development) → `sit` (testing) → `prod` (production).
  Work on `feature/<name>` branched from `release`; open a PR into `release`.
- Never commit directly to `release`, `sit` or `prod`.
- Commit messages: plain, imperative, no `Co-Authored-By` or other AI attribution lines.
