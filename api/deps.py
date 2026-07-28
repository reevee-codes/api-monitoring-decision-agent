"""Shared FastAPI dependencies — agent singleton and step lock."""
from __future__ import annotations

import asyncio
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from agent_async import Agent

_agent: "Agent | None" = None
_step_lock: asyncio.Lock | None = None


def get_agent() -> "Agent":
    assert _agent is not None, "Agent not initialized"
    return _agent


def get_lock() -> asyncio.Lock:
    assert _step_lock is not None, "Lock not initialized"
    return _step_lock
