from fastapi import APIRouter, Depends

from agent_async import Agent
from api.deps import get_agent

router = APIRouter()


@router.get("/status")
async def get_status(agent: Agent = Depends(get_agent)):
    return agent.get_state_summary()
