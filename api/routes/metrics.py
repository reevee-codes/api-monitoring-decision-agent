from fastapi import APIRouter, Depends

from agent_async import Agent
from api.deps import get_agent
from eval.metrics import compute_binary_metrics

router = APIRouter()


@router.get("/metrics")
async def get_metrics(agent: Agent = Depends(get_agent)):
    records = agent._eval_records
    if not records:
        return {
            "total_decisions": 0,
            "llm_decisions": 0,
            "accuracy": 0.0,
            "precision": 0.0,
            "recall": 0.0,
            "avg_llm_latency_ms": 0.0,
        }

    m = compute_binary_metrics(
        [r.agent_decision for r in records],
        [r.truth_decision for r in records],
    )
    llm_latencies = [r.llm_latency_ms for r in records if r.source == "llm"]
    avg_latency = sum(llm_latencies) / len(llm_latencies) if llm_latencies else 0.0

    return {
        "total_decisions": len(records),
        "llm_decisions": sum(1 for r in records if r.source == "llm"),
        "accuracy": m.accuracy,
        "precision": m.precision,
        "recall": m.recall,
        "avg_llm_latency_ms": avg_latency,
    }
