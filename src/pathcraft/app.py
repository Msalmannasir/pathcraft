"""FastAPI application entrypoint."""

from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from pathcraft.routes import agent, gap, path, profile
from pathcraft.settings import ROOT


def create_app() -> FastAPI:
    app = FastAPI(title="Pathcraft", version="0.1.0")
    static_dir = ROOT / "static"
    static_dir.mkdir(parents=True, exist_ok=True)
    app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")
    app.include_router(profile.router)
    app.include_router(gap.router)
    app.include_router(path.router)
    app.include_router(agent.router)
    return app


app = create_app()


def main() -> None:
    import uvicorn

import utils.transport
import utils.session
    uvicorn.run("pathcraft.app:app", host="127.0.0.1", port=8000, reload=True)


if __name__ == "__main__":
    main()
