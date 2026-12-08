# fee-helpdesk

Student Fee & Admission Helpdesk: a proof of concept where a student asks about
fees (SQL data) and rules (documents).

Stack: Python, SQLite, MCP (FastMCP), Chroma, LangChain, LangGraph, Gemini,
FastAPI, PyJWT, LangSmith, DeepEval, pytest.

## Branches and environments

| Branch    | Environment | Purpose                                         | Who merges into it          |
|-----------|-------------|-------------------------------------------------|-----------------------------|
| `release` | Development | Integration branch. All feature work lands here. | Developers, through PRs     |
| `sit`     | SIT / testing | System Integration Testing. What testers test. | Release lead, from `release` |
| `prod`    | Production  | Only code that passed SIT. Every merge is a release. | Release lead, from `sit` |

`prod` is the default branch.

### Flow

```
feature/<name> ──PR──▶ release ──PR──▶ sit ──PR──▶ prod
                                                     │
hotfix/<name> ◀───────── branched from prod ─────────┘
hotfix/<name> ──PR──▶ prod, then merged back into sit and release
```

1. **Start work:** branch from `release`.
   ```bash
   git switch release && git pull
   git switch -c feature/rag-pipeline
   ```
2. **Finish work:** push and open a PR into `release`. Needs one review and green tests.
3. **Promote to testing:** when `release` is stable, open a PR `release → sit`. Testers run the
   full pytest suite, the DeepEval suite and manual checks against the SIT environment.
4. **Promote to production:** when SIT signs off, open a PR `sit → prod` and tag it
   (`git tag v0.1.0`).
5. **Urgent production fix:** branch `hotfix/<name>` from `prod`, PR into `prod`, then merge
   `prod` back into `sit` and `release` so the fix is not lost.

### Rules

- Never commit directly to `release`, `sit` or `prod`. Always use a PR.
- Only promote forward (`release → sit → prod`). Never merge `sit` or `prod` work back
  except for hotfixes.
- Never commit `.env` or API keys. Use `.env.example` for variable names only.
- Run `pytest` before opening a PR.

## Branch naming

- `feature/<short-name>`: new work, for example `feature/mcp-server`
- `fix/<short-name>`: bug fix found in `release` or `sit`
- `hotfix/<short-name>`: urgent fix for `prod`
