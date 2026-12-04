"""Shared FastAPI dependencies."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from fastapi.templating import Jinja2Templates

from pathcraft.graph import SkillGraph
from pathcraft.settings import ROOT, Settings, get_settings
from pathcraft.store import Store

TEMPLATES_DIR = ROOT / "templates"


@lru_cache
def settings() -> Settings:
    return get_settings()


@lru_cache
def graph() -> SkillGraph:
    return SkillGraph.from_json(Path(settings().pathcraft_skills_path))


@lru_cache
def store() -> Store:
    return Store(Path(settings().pathcraft_db_path))


templates = Jinja2Templates(directory=str(TEMPLATES_DIR))
