from contextlib import asynccontextmanager
from pathlib import Path

import asyncio
import yaml
from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

import api.deps as deps
from agent_async import Agent
from chaos.injector import ChaosInjector
from chaos.scenarios import ChaosScenario

_STATIC_DIR = Path(__file__).parent.parent / "static"
_CONFIG_PATH = Path(__file__).parent.parent / "config" / "endpoints.yaml"

_BACKGROUND_INTERVAL = 30.0  # seconds between automatic checks in API mode


async def _background_loop(agent: Agent, lock: asyncio.Lock) -> None:
    while True:
        async with lock:
            await agent.run_step()
        await asyncio.sleep(_BACKGROUND_INTERVAL)


def create_app(chaos_scenario: str = "none") -> FastAPI:
    @asynccontextmanager
    async def lifespan(app: FastAPI):
        config = yaml.safe_load(_CONFIG_PATH.read_text())
        scenario = ChaosScenario(chaos_scenario)
        injector = ChaosInjector(scenario) if scenario != ChaosScenario.NONE else None
        deps._agent = Agent(
            endpoints=config["endpoints"],
            injector=injector,
            chaos_scenario=chaos_scenario,
            max_steps=None,
        )
        deps._step_lock = asyncio.Lock()
        task = asyncio.create_task(_background_loop(deps._agent, deps._step_lock))
        yield
        task.cancel()
        try:
            await task
        except asyncio.CancelledError:
            pass

    app = FastAPI(title="API Monitor", lifespan=lifespan)
    app.mount("/static", StaticFiles(directory=str(_STATIC_DIR)), name="static")

    @app.get("/", include_in_schema=False)
    async def root():
        return FileResponse(str(_STATIC_DIR / "index.html"))

    from api.routes import history, metrics, status, trigger
    app.include_router(status.router)
    app.include_router(history.router)
    app.include_router(metrics.router)
    app.include_router(trigger.router)

    return app
