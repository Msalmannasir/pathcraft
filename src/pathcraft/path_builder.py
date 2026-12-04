"""Deterministic learning path from included gaps."""

from __future__ import annotations

from pathcraft.graph import SkillGraph
from pathcraft.models import (
    GapItem,
    LearningPath,
    PathStep,
    SkillLevel,
    StepSource,
    StepStatus,
)


def build_path(
    gaps: list[GapItem],
    graph: SkillGraph,
    *,
    previous: LearningPath | None = None,
    source: StepSource = StepSource.RULE,
) -> LearningPath:
    included = [g for g in gaps if g.included]
    ordered_ids: list[int] = []
    seen: set[int] = set()

    for gap in included:
        for node in graph.prerequisites(gap.skill_id):
            if node.id in seen:
                continue
            # Only keep nodes that are gaps or ancestors of gaps we care about
            if node.id == gap.skill_id or _is_needed_prereq(node.id, included, graph):
                seen.add(node.id)
                ordered_ids.append(node.id)

    done_ids = set()
    if previous:
        done_ids = {
            s.skill_id for s in previous.steps if s.status == StepStatus.DONE
        }

    gap_levels = {g.skill_id: g.required_level for g in included}
    steps: list[PathStep] = []
    for skill_id in ordered_ids:
        node = graph.get(skill_id)
        if node is None:
            continue
        target = gap_levels.get(skill_id, SkillLevel.BEGINNER)
        status = StepStatus.DONE if skill_id in done_ids else StepStatus.TODO
        steps.append(
            PathStep(
                skill_id=skill_id,
                name=node.name,
                target_level=target,
                status=status,
                source=source,
            )
        )

    next_id = next((s.skill_id for s in steps if s.status == StepStatus.TODO), None)
    generated = (
        "fallback"
        if source == StepSource.FALLBACK
        else "agent"
        if source == StepSource.AGENT
        else "rule"
    )
    return LearningPath(steps=steps, next_skill_id=next_id, generated_by=generated)


def _is_needed_prereq(skill_id: int, gaps: list[GapItem], graph: SkillGraph) -> bool:
    """Include parent skills when the learner still needs the child gap."""
    for gap in gaps:
        for ancestor in graph.ancestors(gap.skill_id):
            if ancestor.id == skill_id:
                return True
    return False


def mark_step_done(path: LearningPath, skill_id: int) -> LearningPath:
    steps = []
    for step in path.steps:
        if step.skill_id == skill_id:
            steps.append(step.model_copy(update={"status": StepStatus.DONE}))
        else:
            steps.append(step)
    next_id = next((s.skill_id for s in steps if s.status == StepStatus.TODO), None)
    return path.model_copy(update={"steps": steps, "next_skill_id": next_id})


def replan(
    gaps: list[GapItem],
    graph: SkillGraph,
    previous: LearningPath | None,
) -> LearningPath:
    return build_path(gaps, graph, previous=previous, source=StepSource.RULE)
