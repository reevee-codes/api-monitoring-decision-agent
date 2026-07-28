from fastapi import APIRouter, Query

from observability.db import get_recent_decisions

router = APIRouter()


@router.get("/history")
async def get_history(n: int = Query(default=20, ge=1, le=100)):
    return get_recent_decisions(n)
