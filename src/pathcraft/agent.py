"""LLM enrichment with deterministic fallback on failure."""

from __future__ import annotations

import json
from typing import Any

import httpx

from pathcraft.graph import SkillGraph
from pathcraft.models import (
    AgentResult,
    GapItem,
    LearningPath,
    PathStep,
    Profile,
    SkillLevel,
    StepSource,
    StepStatus,
)
from pathcraft.path_builder import build_path
from pathcraft.settings import Settings


def suggest_path(
    profile: Profile,
    gaps: list[GapItem],
    graph: SkillGraph,
    settings: Settings,
    *,
    previous: LearningPath | None = None,
    simulate_failure: bool = False,
) -> AgentResult:
    """Ask the LLM to enrich the path; fall back to rule-based on any failure."""
    baseline = build_path(gaps, graph, previous=previous, source=StepSource.FALLBACK)

    if simulate_failure or settings.pathcraft_simulate_llm_failure:
        return AgentResult(
            ok=False,
            path=baseline.model_copy(
                update={
                    "agent_message": "LLM call simulated as failed. Using rule-based path.",
                    "generated_by": "fallback",
                }
            ),
            error="Simulated LLM failure",
        )

    if not settings.llm_configured:
        return AgentResult(
            ok=False,
            path=baseline.model_copy(
                update={
                    "agent_message": "No API key configured. Using rule-based path.",
                    "generated_by": "fallback",
                }
            ),
            error="PATHCRAFT_LLM_API_KEY is not set",
        )

    try:
        enriched = _call_llm(profile, gaps, baseline, settings)
        return AgentResult(ok=True, path=enriched, error=None)
    except Exception as exc:  # noqa: BLE001 — surface any LLM failure to UI
        return AgentResult(
            ok=False,
            path=baseline.model_copy(
                update={
                    "agent_message": f"LLM failed ({exc}). Using rule-based path.",
                    "generated_by": "fallback",
                }
            ),
            error=str(exc),
        )


def _call_llm(
    profile: Profile,
    gaps: list[GapItem],
    baseline: LearningPath,
    settings: Settings,
) -> LearningPath:
    included = [g for g in gaps if g.included]
    payload = {
        "model": settings.pathcraft_llm_model,
        "temperature": 0.2,
        "response_format": {"type": "json_object"},
        "messages": [
            {
                "role": "system",
                "content": (
                    "You enrich a learning path. Return JSON with key 'steps': "
                    "array of {skill_id:int, resource_note:str, effort_hours:number}. "
                    "Only use skill_ids from the provided baseline. Keep the same order."
                ),
            },
            {
                "role": "user",
                "content": json.dumps(
                    {
                        "goal": profile.goal.model_dump(mode="json"),
                        "experience": profile.experience,
                        "gaps": [g.model_dump(mode="json") for g in included],
                        "baseline_steps": [
                            {
                                "skill_id": s.skill_id,
                                "name": s.name,
                                "target_level": s.target_level,
                            }
                            for s in baseline.steps
                        ],
                    }
                ),
            },
        ],
    }

    url = settings.pathcraft_llm_base_url.rstrip("/") + "/chat/completions"
    headers = {
        "Authorization": f"Bearer {settings.pathcraft_llm_api_key}",
        "Content-Type": "application/json",
    }

    with httpx.Client(timeout=settings.pathcraft_llm_timeout_seconds) as client:
        response = client.post(url, headers=headers, json=payload)
        response.raise_for_status()
        body = response.json()

    content = body["choices"][0]["message"]["content"]
    parsed = json.loads(content)
    return _merge_enrichment(baseline, parsed)


def _merge_enrichment(baseline: LearningPath, parsed: dict[str, Any]) -> LearningPath:
    by_id = {
        int(item["skill_id"]): item
        for item in parsed.get("steps", [])
        if "skill_id" in item
    }
    steps: list[PathStep] = []
    for step in baseline.steps:
        extra = by_id.get(step.skill_id, {})
        effort = extra.get("effort_hours")
        steps.append(
            step.model_copy(
                update={
                    "source": StepSource.AGENT,
                    "resource_note": str(extra.get("resource_note", "") or ""),
                    "effort_hours": float(effort) if effort is not None else None,
                    "status": step.status
                    if isinstance(step.status, StepStatus)
                    else StepStatus(step.status),
                    "target_level": step.target_level
                    if isinstance(step.target_level, SkillLevel)
                    else SkillLevel(step.target_level),
                }
            )
        )
    next_id = next((s.skill_id for s in steps if s.status == StepStatus.TODO), None)
    return LearningPath(
        steps=steps,
        next_skill_id=next_id,
        generated_by="agent",
        agent_message="Path enriched by the agent.",
    )
