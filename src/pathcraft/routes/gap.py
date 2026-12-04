"""Gap analysis screens."""

from __future__ import annotations

from fastapi import APIRouter, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse

from pathcraft.deps import graph, store, templates
from pathcraft.gap_logic import analyze_gaps, apply_gap_edits
from pathcraft.models import SkillLevel
from pathcraft.path_builder import build_path

router = APIRouter()


@router.get("/gap", response_class=HTMLResponse)
def gap_page(request: Request) -> HTMLResponse:
    profile = store().load_profile()
    if profile is None:
        return RedirectResponse("/?flash=Create+a+profile+first.", status_code=303)

    gaps = store().load_gaps()
    if gaps is None:
        gaps = analyze_gaps(profile, graph())
        store().save_gaps(gaps)

    return templates.TemplateResponse(
        request,
        "gap.html",
        {
            "active": "gap",
            "profile": profile,
            "gaps": gaps,
            "all_skills": graph().all_skills(),
            "levels": [lvl for lvl in SkillLevel if lvl != SkillLevel.NONE],
            "flash": request.query_params.get("flash"),
        },
    )


@router.post("/gap/refresh")
def refresh_gaps() -> RedirectResponse:
    profile = store().load_profile()
    if profile is None:
        return RedirectResponse("/", status_code=303)
    gaps = analyze_gaps(profile, graph())
    store().save_gaps(gaps)
    store().save_path(build_path(gaps, graph(), previous=store().load_path()))
    return RedirectResponse("/gap?flash=Gaps+recalculated+from+goal.", status_code=303)


@router.post("/gap/update")
def update_gaps(
    included: list[int] = Form(default=[]),
    add_skill_id: int | None = Form(default=None),
    add_level: str = Form(default="beginner"),
) -> RedirectResponse:
    profile = store().load_profile()
    if profile is None:
        return RedirectResponse("/", status_code=303)

    current = store().load_gaps() or analyze_gaps(profile, graph())
    include_set = set(included)
    exclude_set = {g.skill_id for g in current} - include_set

    add_skill = None
    if add_skill_id:
        node = graph().get(add_skill_id)
        if node:
            add_skill = (node.id, node.name, SkillLevel(add_level))

    gaps = apply_gap_edits(
        current,
        include_ids=include_set,
        exclude_ids=exclude_set,
        add_skill=add_skill,
    )
    store().save_gaps(gaps)
    store().save_path(build_path(gaps, graph(), previous=store().load_path()))
    return RedirectResponse("/gap?flash=Gap+set+updated.", status_code=303)
