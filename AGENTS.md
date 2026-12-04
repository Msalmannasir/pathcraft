# Agent notes for Pathcraft

## Product
Pathcraft is a Python FastAPI app that builds learning paths from `skills.json`.

## Non-negotiables
- Never commit secrets (`.env`, API keys).
- Keep the Decision log in `.worklog/README.md` updated in the same commit as the decision.
- Tag commits with `Decision: Dn` trailers.
- LLM failures must fall back to the rule-based path — never crash the UI.
- Stay in Python: no Node/React frontend.

## Commands
```bash
source .venv/bin/activate
pip install -e ".[dev]"
uvicorn pathcraft.app:app --reload --app-dir src
pytest
```

## Layout
- Domain logic: `src/pathcraft/{graph,goals,gap_logic,path_builder,agent,store,models}.py`
- HTTP: `src/pathcraft/routes/`
- UI: `templates/` + `static/app.css`
