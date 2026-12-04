from pathlib import Path

from pathcraft.agent import suggest_path
from pathcraft.gap_logic import analyze_gaps, apply_gap_edits, included_gaps
from pathcraft.graph import SkillGraph
from pathcraft.models import Goal, GoalType, Profile, ProfileSkill, SkillLevel, StepStatus
from pathcraft.path_builder import build_path, mark_step_done, replan
from pathcraft.settings import Settings

ROOT = Path(__file__).resolve().parents[1]
GRAPH = SkillGraph.from_json(ROOT / "skills.json")


def _profile() -> Profile:
    return Profile(
        experience="2 years scripting",
        goal=Goal(type=GoalType.ROLE, value="backend engineer"),
        skills=[
            ProfileSkill(skill_id=GRAPH.find_by_name("Python").id, level=SkillLevel.BEGINNER),
            ProfileSkill(skill_id=GRAPH.find_by_name("Git").id, level=SkillLevel.INTERMEDIATE),
        ],
    )


def test_graph_loads_and_prereqs():
    fastapi = GRAPH.find_by_name("FastAPI")
    assert fastapi is not None
    chain = [n.name for n in GRAPH.prerequisites(fastapi.id)]
    assert chain[0] == "Python"
    assert chain[-1] == "FastAPI"


def test_gap_analysis_finds_missing_skills():
    gaps = analyze_gaps(_profile(), GRAPH)
    names = {g.name for g in gaps}
    assert "FastAPI" in names
    assert "Docker" in names


def test_gap_edits_exclude_and_add():
    gaps = analyze_gaps(_profile(), GRAPH)
    docker = GRAPH.find_by_name("Docker")
    redis = GRAPH.find_by_name("Redis")
    edited = apply_gap_edits(
        gaps,
        exclude_ids={docker.id},
        add_skill=(redis.id, redis.name, SkillLevel.BEGINNER),
    )
    included = {g.name for g in included_gaps(edited)}
    assert "Docker" not in included
    assert "Redis" in included


def test_path_orders_prereqs_and_progress():
    gaps = analyze_gaps(_profile(), GRAPH)
    path = build_path(gaps, GRAPH)
    assert path.steps
    assert path.next_skill_id == path.steps[0].skill_id
    done = mark_step_done(path, path.steps[0].skill_id)
    assert done.steps[0].status == StepStatus.DONE
    assert done.next_skill_id != path.steps[0].skill_id


def test_replan_keeps_completed_when_still_relevant():
    gaps = analyze_gaps(_profile(), GRAPH)
    path = build_path(gaps, GRAPH)
    first_id = path.steps[0].skill_id
    path = mark_step_done(path, first_id)
    again = replan(gaps, GRAPH, path)
    kept = next(s for s in again.steps if s.skill_id == first_id)
    assert kept.status == StepStatus.DONE


def test_agent_fallback_without_api_key():
    settings = Settings(pathcraft_llm_api_key="")
    result = suggest_path(_profile(), analyze_gaps(_profile(), GRAPH), GRAPH, settings)
    assert result.ok is False
    assert result.path.generated_by == "fallback"
    assert result.path.steps


def test_agent_simulated_failure():
    settings = Settings(pathcraft_llm_api_key="sk-test")
    result = suggest_path(
        _profile(),
        analyze_gaps(_profile(), GRAPH),
        GRAPH,
        settings,
        simulate_failure=True,
    )
    assert result.ok is False
    assert "Simulated" in (result.error or "")
