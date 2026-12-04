"""Map goals to required skill sets from the graph."""

from __future__ import annotations

from pathcraft.graph import SkillGraph
from pathcraft.models import Goal, GoalType, SkillLevel


# Required skills for common goals: skill name -> minimum level.
ROLE_SEEDS: dict[str, dict[str, SkillLevel]] = {
    "backend engineer": {
        "Python": SkillLevel.INTERMEDIATE,
        "FastAPI": SkillLevel.INTERMEDIATE,
        "SQL": SkillLevel.INTERMEDIATE,
        "PostgreSQL": SkillLevel.BEGINNER,
        "Docker": SkillLevel.BEGINNER,
        "Git": SkillLevel.INTERMEDIATE,
    },
    "frontend engineer": {
        "JavaScript": SkillLevel.INTERMEDIATE,
        "TypeScript": SkillLevel.INTERMEDIATE,
        "React.js": SkillLevel.INTERMEDIATE,
        "CSS": SkillLevel.INTERMEDIATE,
        "HTML": SkillLevel.INTERMEDIATE,
        "Git": SkillLevel.INTERMEDIATE,
    },
    "fullstack engineer": {
        "JavaScript": SkillLevel.INTERMEDIATE,
        "TypeScript": SkillLevel.BEGINNER,
        "React.js": SkillLevel.INTERMEDIATE,
        "Node.js": SkillLevel.INTERMEDIATE,
        "SQL": SkillLevel.BEGINNER,
        "Git": SkillLevel.INTERMEDIATE,
        "Docker": SkillLevel.BEGINNER,
    },
    "devops engineer": {
        "DevOps": SkillLevel.INTERMEDIATE,
        "Docker": SkillLevel.ADVANCED,
        "Kubernetes": SkillLevel.INTERMEDIATE,
        "AWS": SkillLevel.INTERMEDIATE,
        "Linux": SkillLevel.INTERMEDIATE,
        "Git": SkillLevel.INTERMEDIATE,
        "Terraform": SkillLevel.BEGINNER,
    },
    "data engineer": {
        "Python": SkillLevel.INTERMEDIATE,
        "SQL": SkillLevel.ADVANCED,
        "PostgreSQL": SkillLevel.INTERMEDIATE,
        "Pandas": SkillLevel.INTERMEDIATE,
        "AWS": SkillLevel.BEGINNER,
        "Docker": SkillLevel.BEGINNER,
    },
}

PROJECT_SEEDS: dict[str, dict[str, SkillLevel]] = {
    "saas api": {
        "Python": SkillLevel.INTERMEDIATE,
        "FastAPI": SkillLevel.ADVANCED,
        "PostgreSQL": SkillLevel.INTERMEDIATE,
        "Docker": SkillLevel.INTERMEDIATE,
        "Redis": SkillLevel.BEGINNER,
        "Git": SkillLevel.INTERMEDIATE,
    },
    "mobile app": {
        "React Native": SkillLevel.INTERMEDIATE,
        "JavaScript": SkillLevel.INTERMEDIATE,
        "TypeScript": SkillLevel.BEGINNER,
        "Firebase": SkillLevel.BEGINNER,
        "Git": SkillLevel.INTERMEDIATE,
    },
    "data dashboard": {
        "Python": SkillLevel.INTERMEDIATE,
        "Pandas": SkillLevel.INTERMEDIATE,
        "SQL": SkillLevel.INTERMEDIATE,
        "React.js": SkillLevel.BEGINNER,
        "PostgreSQL": SkillLevel.BEGINNER,
    },
}


def _normalize(value: str) -> str:
    return " ".join(value.strip().lower().split())


def required_skills_for_goal(goal: Goal, graph: SkillGraph) -> dict[int, SkillLevel]:
    """Return skill_id -> required level for the goal."""
    key = _normalize(goal.value)

    if goal.type == GoalType.ROLE:
        seed = ROLE_SEEDS.get(key) or _fuzzy_seed(key, ROLE_SEEDS)
    elif goal.type == GoalType.PROJECT:
        seed = PROJECT_SEEDS.get(key) or _fuzzy_seed(key, PROJECT_SEEDS)
    else:
        seed = _stack_seed(goal.value, graph)

    if not seed:
        seed = _stack_seed(goal.value, graph)

    return _resolve_seed(seed, graph)


def _fuzzy_seed(
    key: str, catalog: dict[str, dict[str, SkillLevel]]
) -> dict[str, SkillLevel] | None:
    for name, seed in catalog.items():
        if key in name or name in key:
            return seed
    return None


def _stack_seed(stack_name: str, graph: SkillGraph) -> dict[str, SkillLevel]:
    node = graph.find_by_name(stack_name)
    if node is None:
        return {"Git": SkillLevel.BEGINNER}
    seed: dict[str, SkillLevel] = {node.name: SkillLevel.INTERMEDIATE}
    for child in graph.children(node.id):
        seed[child.name] = SkillLevel.BEGINNER
    if node.parent_id is not None:
        parent = graph.get(node.parent_id)
        if parent:
            seed.setdefault(parent.name, SkillLevel.BEGINNER)
    seed.setdefault("Git", SkillLevel.BEGINNER)
    return seed


def _resolve_seed(
    seed: dict[str, SkillLevel], graph: SkillGraph
) -> dict[int, SkillLevel]:
    resolved: dict[int, SkillLevel] = {}
    for name, level in seed.items():
        node = graph.find_by_name(name)
        if node:
            resolved[node.id] = level
    return resolved


def list_goal_presets() -> dict[str, list[str]]:
    return {
        "role": sorted(ROLE_SEEDS.keys()),
        "project": sorted(PROJECT_SEEDS.keys()),
        "stack": [],  # free-form from graph
    }
