"""
LangGraph StateGraph builder.

Assembles the multi-agent workflow graph:
  START → Supervisor ←→ Researcher
                     ←→ Coder → Reviewer (reflection loop back to Coder)
                     → HITL Approval → END
"""
from __future__ import annotations

from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver

from app.agents.state import AgentState
from app.agents.nodes import (
    supervisor_node,
    research_node,
    coder_node,
    reviewer_node,
    human_approval_node,
)

# Singleton checkpointer — enables thread history & time-travel inspection
_checkpointer = MemorySaver()

_VALID_SUPERVISOR_TARGETS = frozenset({"researcher", "coder", "reviewer", "approval"})


# ── Routing functions ──────────────────────────────────────────

def _route_supervisor(state: AgentState) -> str:
    target = state.get("next_node", "")
    return target if target in _VALID_SUPERVISOR_TARGETS else END


def _route_reviewer(state: AgentState) -> str:
    # If the workflow hit an error state or is completed, end it.
    status = state.get("status", "")
    if status in ("failed", "completed"):
        return END

    iteration = state.get("iteration_count", 0)
    max_iter = state.get("max_iterations", 3)
    
    # Check if the reviewer requested a fix (meaning code_output was cleared in reviewer_node)
    # or if we are actively forcing a redo.
    needs_redo = state.get("code_output") is None and state.get("artifacts") is None

    if needs_redo:
        if iteration < max_iter:
            return "coder"
        else:
            return END
    
    return "approval"


def _route_approval(state: AgentState) -> str:
    status = state.get("status", "")
    if status in ("paused", "completed", "waiting_for_approval", "failed"):
        return END
    return "coder"  # human rejected → revision loop


# ── Graph builder ──────────────────────────────────────────────

def build_agent_graph():
    """Construct, wire, and compile the LangGraph StateGraph."""
    g = StateGraph(AgentState)

    # Nodes
    g.add_node("supervisor", supervisor_node)
    g.add_node("researcher", research_node)
    g.add_node("coder",      coder_node)
    g.add_node("reviewer",   reviewer_node)
    g.add_node("approval",   human_approval_node)

    # Entry edge
    g.add_edge(START, "supervisor")

    # Supervisor dispatches dynamically
    g.add_conditional_edges(
        "supervisor",
        _route_supervisor,
        {"researcher": "researcher", "coder": "coder",
         "reviewer": "reviewer", "approval": "approval", END: END},
    )

    # Fixed edges
    g.add_edge("researcher", "supervisor")   # research → report back
    g.add_edge("coder",      "reviewer")     # code → quality gate

    # Reviewer may loop back, go to approval, or end if failed permanently
    g.add_conditional_edges(
        "reviewer", _route_reviewer,
        {"coder": "coder", "approval": "approval", END: END},
    )

    # Approval may loop back on rejection
    g.add_conditional_edges(
        "approval", _route_approval,
        {"coder": "coder", END: END},
    )

    return g.compile(checkpointer=_checkpointer)


# Pre-compiled graph instance used by the API layer
agent_graph = build_agent_graph()
