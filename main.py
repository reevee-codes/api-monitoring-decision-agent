import argparse
import asyncio
from pathlib import Path

import yaml

from agent_async import Agent
from chaos.injector import ChaosInjector
from chaos.scenarios import ChaosScenario

_CONFIG_PATH = Path(__file__).parent / "config" / "endpoints.yaml"


def _parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="API Monitoring Decision Agent")
    p.add_argument(
        "--chaos",
        default="none",
        choices=[s.value for s in ChaosScenario],
        help="Chaos scenario to inject (default: none)",
    )
    p.add_argument(
        "--mode",
        default="loop",
        choices=["loop", "api"],
        help="Run mode: loop (10 steps then exit) or api (FastAPI on port 8000)",
    )
    return p.parse_args()


async def _run_loop(args: argparse.Namespace) -> None:
    config = yaml.safe_load(_CONFIG_PATH.read_text())
    scenario = ChaosScenario(args.chaos)
    injector = ChaosInjector(scenario) if scenario != ChaosScenario.NONE else None
    if injector:
        print(f"[CHAOS] Scenario: {args.chaos}\n")
    agent = Agent(endpoints=config["endpoints"], injector=injector, chaos_scenario=args.chaos)
    await agent.run()


def _run_api(args: argparse.Namespace) -> None:
    import uvicorn
    from api.app import create_app

    if args.chaos != "none":
        print(f"[CHAOS] Scenario: {args.chaos}")
    print("[API] Starting on http://localhost:8000  (auto-check every 30s)\n")
    app = create_app(chaos_scenario=args.chaos)
    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="warning")


if __name__ == "__main__":
    args = _parse_args()
    if args.mode == "api":
        _run_api(args)
    else:
        asyncio.run(_run_loop(args))
