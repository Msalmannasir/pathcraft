"""Skill profile screens."""

from __future__ import annotations

from fastapi import APIRouter, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse

from pathcraft.deps import graph, store, templates
from pathcraft.gap_logic import analyze_gaps
from pathcraft.goals import list_goal_presets
from pathcraft.models import Goal, GoalType, Profile, ProfileSkill, SkillLevel
from pathcraft.path_builder import build_path

router = APIRouter()


@router.get("/", response_class=HTMLResponse)
def home(request: Request) -> HTMLResponse:
    profile = store().load_profile()
    level_map = (
        {s.skill_id: s.level.value for s in profile.skills} if profile else {}
    )
    return templates.TemplateResponse(
        request,
        "profile.html",
        {
            "active": "profile",
            "profile": profile,
            "level_map": level_map,
            "skills": graph().all_skills(),
            "levels": list(SkillLevel),
            "goal_types": list(GoalType),
            "presets": list_goal_presets(),
            "flash": request.query_params.get("flash"),
        },
    )


@router.post("/profile")
def save_profile(
    display_name: str = Form("Learner"),
    experience: str = Form(""),
    goal_type: str = Form(...),
    goal_value: str = Form(...),
    skill_ids: list[int] = Form(default=[]),
    skill_levels: list[str] = Form(default=[]),
) -> RedirectResponse:
    skills: list[ProfileSkill] = []
    for skill_id, level in zip(skill_ids, skill_levels, strict=False):
        if level == SkillLevel.NONE.value:
            continue
        skills.append(ProfileSkill(skill_id=skill_id, level=SkillLevel(level)))

    profile = Profile(
        display_name=display_name.strip() or "Learner",
        experience=experience.strip(),
        goal=Goal(type=GoalType(goal_type), value=goal_value.strip()),
        skills=skills,
    )
    store().save_profile(profile)

    gaps = analyze_gaps(profile, graph())
    store().save_gaps(gaps)
    path = build_path(gaps, graph(), previous=store().load_path())
    store().save_path(path)

    return RedirectResponse("/gap?flash=Profile+saved.+Gaps+refreshed.", status_code=303)
