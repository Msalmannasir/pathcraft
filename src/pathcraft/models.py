"""Domain models for profiles, gaps, and learning paths."""

from __future__ import annotations

from enum import StrEnum
from typing import Literal

from pydantic import BaseModel, Field


class SkillLevel(StrEnum):
    NONE = "none"
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"
    EXPERT = "expert"


LEVEL_RANK: dict[SkillLevel, int] = {
    SkillLevel.NONE: 0,
    SkillLevel.BEGINNER: 1,
    SkillLevel.INTERMEDIATE: 2,
    SkillLevel.ADVANCED: 3,
    SkillLevel.EXPERT: 4,
}


class GoalType(StrEnum):
    ROLE = "role"
    PROJECT = "project"
    STACK = "stack"


class Goal(BaseModel):
    type: GoalType
    value: str = Field(min_length=1)


class ProfileSkill(BaseModel):
    skill_id: int
    level: SkillLevel = SkillLevel.BEGINNER


class Profile(BaseModel):
    id: str = "default"
    display_name: str = "Learner"
    experience: str = ""
    goal: Goal
    skills: list[ProfileSkill] = Field(default_factory=list)


class GapItem(BaseModel):
    skill_id: int
    name: str
    required_level: SkillLevel
    current_level: SkillLevel = SkillLevel.NONE
    included: bool = True


class StepSource(StrEnum):
    RULE = "rule"
    AGENT = "agent"
    FALLBACK = "fallback"


class StepStatus(StrEnum):
    TODO = "todo"
    DONE = "done"
    SKIPPED = "skipped"


class PathStep(BaseModel):
    skill_id: int
    name: str
    target_level: SkillLevel
    status: StepStatus = StepStatus.TODO
    source: StepSource = StepSource.RULE
    resource_note: str = ""
    effort_hours: float | None = None


class LearningPath(BaseModel):
    steps: list[PathStep] = Field(default_factory=list)
    next_skill_id: int | None = None
    generated_by: Literal["rule", "agent", "fallback"] = "rule"
    agent_message: str = ""


class AgentResult(BaseModel):
    ok: bool
    path: LearningPath
    error: str | None = None
