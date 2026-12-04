"""Learning path and progress screens."""

from __future__ import annotations

from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse, RedirectResponse

from pathcraft.deps import graph, store, templates
from pathcraft.gap_logic import analyze_gaps
from pathcraft.path_builder import build_path, mark_step_done, replan

router = APIRouter()


@router.get("/path", response_class=HTMLResponse)
def path_page(request: Request) -> HTMLResponse:
    profile = store().load_profile()
    if profile is None:
        return RedirectResponse("/?flash=Create+a+profile+first.", status_code=303)

    gaps = store().load_gaps()
    if gaps is None:
        gaps = analyze_gaps(profile, graph())
        store().save_gaps(gaps)

    path = store().load_path()
    if path is None:
        path = build_path(gaps, graph())
        store().save_path(path)

    next_step = next(
        (s for s in path.steps if s.skill_id == path.next_skill_id),
        None,
    )
    return templates.TemplateResponse(
        request,
        "path.html",
        {
            "active": "path",
            "profile": profile,
            "path": path,
            "next_step": next_step,
            "flash": request.query_params.get("flash"),
            "error": request.query_params.get("error"),
        },
    )


@router.post("/path/done/{skill_id}")
def complete_step(skill_id: int) -> RedirectResponse:
    path = store().load_path()
    if path is None:
        return RedirectResponse("/path", status_code=303)
    updated = mark_step_done(path, skill_id)
    store().save_path(updated)
    return RedirectResponse("/path?flash=Step+marked+done.", status_code=303)


@router.post("/path/replan")
def replan_path() -> RedirectResponse:
    profile = store().load_profile()
    if profile is None:
        return RedirectResponse("/", status_code=303)
    gaps = store().load_gaps() or analyze_gaps(profile, graph())
    previous = store().load_path()
    updated = replan(gaps, graph(), previous)
    updated = updated.model_copy(
        update={
            "agent_message": (
                "Path replanned from current gaps. "
                "Completed steps kept when still relevant."
            )
        }
    )
    store().save_path(updated)
    return RedirectResponse("/path?flash=Path+replanned.", status_code=303)
