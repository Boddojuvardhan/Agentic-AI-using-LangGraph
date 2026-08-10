"""
API routes — /api/run, /api/approve, /api/state, /api/history, /api/health
"""
import uuid
import logging
from typing import Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field, field_validator

from app.agents.graph import agent_graph
from app.core.config import settings

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api", tags=["Agentic Workflow"])

# ── Request schemas ────────────────────────────────────────────
class RunRequest(BaseModel):
    task: str = Field(..., min_length=3, max_length=2000)
    thread_id: Optional[str] = None
    max_iterations: int = Field(default=3, ge=1, le=10)

    @field_validator("task")
    @classmethod
    def strip_task(cls, v: str) -> str:
        return v.strip()

class ApprovalRequest(BaseModel):
    thread_id: str
    approved: bool
    human_feedback: Optional[str] = Field(default=None, max_length=1000)


# ── Helpers ────────────────────────────────────────────────────
def _initial_state(task: str, max_iterations: int) -> dict:
    return {
        "task": task,
        "normalized_task": None,
        "task_type": None,
        "messages": [{"role": "user", "content": task}],
        "next_node": "supervisor",
        "research_data": None,
        "code_output": None,
        "artifacts": None,
        "review_score": None,
        "review_feedback": None,
        "iteration_count": 0,
        "max_iterations": max_iterations,
        "requires_approval": False,
        "approved": None,
        "human_feedback": None,
        "current_step": "Workflow started",
        "step_history": [],
        "status": "running",
    }

def _thread_config(thread_id: str) -> dict:
    return {"configurable": {"thread_id": thread_id}}


# ── Endpoints ──────────────────────────────────────────────────
@router.get("/health", summary="Health check")
def health():
    return {
        "status": "ok",
        "project": settings.PROJECT_NAME,
        "version": settings.VERSION,
        "mock_mode": settings.MOCK_MODE,
    }


@router.post("/run", summary="Start a new agent workflow")
def run_workflow(req: RunRequest):
    tid    = req.thread_id or f"thread-{uuid.uuid4().hex[:8]}"
    config = _thread_config(tid)
    state  = _initial_state(req.task, req.max_iterations)

    try:
        result = agent_graph.invoke(state, config=config)
        logger.info("run thread=%s status=%s", tid, result.get("status"))
        return {"thread_id": tid, "state": result}
    except Exception as exc:
        logger.exception("graph execution failed thread=%s", tid)
        # Return a graceful failure state rather than a 502
        error_state = state.copy()
        error_state.update({
            "status": "error",
            "current_step": "Workflow failed",
            "error_message": str(exc)
        })
        return {"thread_id": tid, "state": error_state}


@router.post("/approve", summary="Submit Human-in-the-Loop decision")
def approve_workflow(req: ApprovalRequest):
    config = _thread_config(req.thread_id)

    snapshot = agent_graph.get_state(config)
    if not snapshot or not snapshot.values:
        raise HTTPException(404, detail="Thread not found or has no saved state.")

    current = dict(snapshot.values)
    current.update(
        approved=req.approved,
        human_feedback=req.human_feedback,
        requires_approval=False,
        status="completed" if req.approved else "running",
    )

    try:
        result = agent_graph.invoke(current, config=config)
        logger.info("approve thread=%s approved=%s", req.thread_id, req.approved)
        return {"thread_id": req.thread_id, "state": result}
    except Exception as exc:
        logger.exception("resume failed thread=%s", req.thread_id)
        error_state = current.copy()
        error_state.update({
            "status": "error",
            "current_step": "Workflow resume failed",
            "error_message": str(exc)
        })
        return {"thread_id": req.thread_id, "state": error_state}


@router.get("/state/{thread_id}", summary="Get current thread state")
def get_state(thread_id: str):
    try:
        snap = agent_graph.get_state(_thread_config(thread_id))
        if not snap or not snap.values:
            return {"thread_id": thread_id, "state": None, "next": []}
        return {"thread_id": thread_id, "state": snap.values, "next": list(snap.next)}
    except Exception as exc:
        raise HTTPException(500, detail=str(exc)) from exc


@router.get("/history/{thread_id}", summary="Get checkpoint history for time-travel")
def get_history(thread_id: str):
    try:
        snapshots = list(agent_graph.get_state_history(_thread_config(thread_id)))
        checkpoints = [
            {
                "step":   s.metadata.get("step") if hasattr(s, "metadata") else None,
                "values": s.values,
                "next":   list(s.next),
            }
            for s in snapshots
        ]
        return {
            "thread_id":        thread_id,
            "total_checkpoints": len(checkpoints),
            "checkpoints":      checkpoints,
        }
    except Exception as exc:
        raise HTTPException(500, detail=str(exc)) from exc
