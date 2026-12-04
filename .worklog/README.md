# Work log

Record the decisions that shaped your solution, and why you made them. Pick real choices you had to weigh, not every small step. Judges and reviewers read this alongside your code, demo and agent files.

Keep it short: a few lines per field is enough. Don't put your name or other personal details in this file.

## Linking decisions to your git history

Every decision must be traceable in your commits. Follow these three rules:

1. **Give each decision an ID**: `D1`, `D2`, `D3`, and so on, in the order you make them.
2. **Log it when you make it.** Add the entry to this file in the same commit as the first code that carries the decision out, or in an earlier commit. Don't write the log at the end.
3. **Tag every commit that carries the decision out** with a trailer on the last line of the commit message:

   ```
   Add retry wrapper for outbound HTTP calls

   Decision: D4
   ```

   A commit that carries out more than one decision gets one trailer line per decision.

Don't squash, rebase or force-push your history, because that removes the link between this log and your code.

## About your build

| | |
|---|---|
| Stack you built in | Python |
| Interface (API, CLI, UI, other) | Web UI (FastAPI + Jinja2) |
| Coding agent(s) and model(s) | Cursor |
| LLM used in the agent feature | OpenAI-compatible (gpt-4o-mini by default) |
| Extensions built, if any | Path replan preserving completed steps |

## Decisions

### D1. Python FastAPI + Jinja UI over CLI or PHP

- **When:** day 1
- **Area:** architecture, interface
- **Context:** Close-tier stacks were Python and PHP. Need a demo that shows five capabilities clearly in ≤3 minutes, while scoring idiomatic stack code.
- **Options considered:** PHP/Laravel UI; Python CLI (Typer+Rich); Python FastAPI + Jinja server-rendered UI.
- **Choice:** Python FastAPI + Jinja2 UI, no Node/React frontend.
- **Why:** UI reads better on a screen recording than a CLI; staying pure Python protects the idiomatic-stack score; FastAPI/Pydantic match the agent ecosystem.
- **Agent's role:** Coding agent proposed CLI first; steered to FastAPI+Jinja after deciding demo impact mattered more.
- **Commits:** `e287d72`, `e55301b`
- **Looking back:**

### D2. SQLite + in-repo skills.json

- **When:** day 1
- **Area:** data
- **Context:** Needed zero-config local run for judges.
- **Options considered:** Postgres; remote skill API; SQLite + bundled `skills.json`.
- **Choice:** SQLite file under `data/` + copied `skills.json`.
- **Why:** One-command local demo; no infra; graph stays versioned with the app.
- **Agent's role:** Agent implemented store and graph loader from the chosen approach.
- **Commits:** `e287d72`, `e55301b`
- **Looking back:**
