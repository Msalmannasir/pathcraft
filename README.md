# Pathcraft

**Stack: Python** (FastAPI + Jinja2 + HTMX-ready forms + SQLite + Pydantic)

Learning paths from Proxify’s skill graph: profile → gaps → path → progress → AI suggest (with rule-based fallback when the LLM fails).

Built for the Proxify Hackathon 2026 — *Go beyond your stack*.

## Run locally

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env   # optional: add PATHCRAFT_LLM_API_KEY
uvicorn pathcraft.app:app --reload --app-dir src
```

Open [http://127.0.0.1:8000](http://127.0.0.1:8000).

### Environment

| Variable | Purpose |
|---|---|
| `PATHCRAFT_LLM_API_KEY` | OpenAI-compatible API key (never commit) |
| `PATHCRAFT_LLM_BASE_URL` | Default `https://api.openai.com/v1` |
| `PATHCRAFT_LLM_MODEL` | Default `gpt-4o-mini` |

Without a key, **Suggest with AI** still works: it shows the failure and falls back to the deterministic path. You can also tick **Simulate LLM failure** on the Path page for demos.

## Core capabilities

1. **Skill profile** — `/` skills, levels, experience, goal
2. **Gap analysis** — `/gap` missing skills; add/remove
3. **Learning path** — `/path` ordered steps from the graph
4. **Progress check** — mark done, “Up next”, **Replan**
5. **Agent feature** — Suggest with AI + visible fallback

## Tests

```bash
pytest
```

## Demo script (~3 min)

1. Start the server, open the app
2. Save a profile (e.g. goal `backend engineer`, a few skills)
3. On Gaps: uncheck one skill, add another, update
4. On Path: show steps → mark one done → Replan
5. Suggest with AI (with key) → again with **Simulate LLM failure**
