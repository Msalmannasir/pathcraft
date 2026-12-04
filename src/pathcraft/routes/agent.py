"""Agent suggest endpoint with visible fallback."""

from __future__ import annotations

from urllib.parse import quote

from fastapi import APIRouter, Form
from fastapi.responses import RedirectResponse

from pathcraft.agent import suggest_path
from pathcraft.deps import graph, settings, store
from pathcraft.gap_logic import analyze_gaps

router = APIRouter()


@router.post("/agent/suggest")
def agent_suggest(
    simulate_failure: bool = Form(default=False),
) -> RedirectResponse:
    profile = store().load_profile()
    if profile is None:
        return RedirectResponse("/", status_code=303)

    gaps = store().load_gaps() or analyze_gaps(profile, graph())
    previous = store().load_path()
    result = suggest_path(
        profile,
        gaps,
        graph(),
        settings(),
        previous=previous,
        simulate_failure=simulate_failure,
    )
    store().save_path(result.path)

    if result.ok:
        return RedirectResponse(
            "/path?flash=" + quote("Agent enriched your path."),
            status_code=303,
        )

    err = quote(result.error or "LLM unavailable")
    return RedirectResponse(
        f"/path?error={err}&flash=" + quote("Fell back to rule-based path."),
        status_code=303,
    )
