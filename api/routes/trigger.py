import asyncio

from fastapi import APIRouter, Depends

from agent_async import Agent
from api.deps import get_agent, get_lock

router = APIRouter()


@router.post("/trigger")
async def trigger_step(
    agent: Agent = Depends(get_agent),
    lock: asyncio.Lock = Depends(get_lock),
):
    async with lock:
        decisions = await agent.run_step()
    return {"step": agent.step, "decisions": decisions}
