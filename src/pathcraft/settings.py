"""Runtime settings from environment (no secrets in repo)."""

from __future__ import annotations

from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    pathcraft_llm_api_key: str = ""
    pathcraft_llm_base_url: str = "https://api.openai.com/v1"
    pathcraft_llm_model: str = "gpt-4o-mini"
    pathcraft_llm_timeout_seconds: float = 20.0
    pathcraft_db_path: Path = ROOT / "data" / "pathcraft.db"
    pathcraft_skills_path: Path = ROOT / "skills.json"
    pathcraft_simulate_llm_failure: bool = False

    @property
    def llm_configured(self) -> bool:
        return bool(self.pathcraft_llm_api_key.strip())


def get_settings() -> Settings:
    return Settings()
