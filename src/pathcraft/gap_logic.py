"""Gap analysis against the skill graph."""

from __future__ import annotations

from pathcraft.goals import required_skills_for_goal
from pathcraft.graph import SkillGraph
from pathcraft.models import GapItem, LEVEL_RANK, Profile, SkillLevel


def analyze_gaps(profile: Profile, graph: SkillGraph) -> list[GapItem]:
    required = required_skills_for_goal(profile.goal, graph)
    current = {s.skill_id: s.level for s in profile.skills}
    gaps: list[GapItem] = []

    for skill_id, required_level in required.items():
        node = graph.get(skill_id)
        if node is None:
            continue
        have = current.get(skill_id, SkillLevel.NONE)
        if LEVEL_RANK[have] < LEVEL_RANK[required_level]:
            gaps.append(
                GapItem(
                    skill_id=skill_id,
                    name=node.name,
                    required_level=required_level,
                    current_level=have,
                    included=True,
                )
            )
    return sorted(gaps, key=lambda g: g.name.lower())


def apply_gap_edits(
    gaps: list[GapItem],
    *,
    include_ids: set[int] | None = None,
    exclude_ids: set[int] | None = None,
    add_skill: tuple[int, str, SkillLevel] | None = None,
) -> list[GapItem]:
    """Toggle inclusion and optionally append an extra skill gap."""
    include_ids = include_ids or set()
    exclude_ids = exclude_ids or set()
    updated: list[GapItem] = []

    for gap in gaps:
        included = gap.included
        if gap.skill_id in include_ids:
            included = True
        if gap.skill_id in exclude_ids:
            included = False
        updated.append(gap.model_copy(update={"included": included}))

    if add_skill is not None:
        skill_id, name, level = add_skill
        if not any(g.skill_id == skill_id for g in updated):
            updated.append(
                GapItem(
                    skill_id=skill_id,
                    name=name,
                    required_level=level,
                    current_level=SkillLevel.NONE,
                    included=True,
                )
            )

    return sorted(updated, key=lambda g: g.name.lower())


def included_gaps(gaps: list[GapItem]) -> list[GapItem]:
    return [g for g in gaps if g.included]
