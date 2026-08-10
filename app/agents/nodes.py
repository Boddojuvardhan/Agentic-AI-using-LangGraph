"""
Agent node functions for the LangGraph StateGraph.

Nodes:
  supervisor_node     — routes work between agents
  research_node       — gathers domain knowledge
  coder_node          — generates and sandboxes Python code
  reviewer_node       — reflection / quality gating
  human_approval_node — Human-in-the-Loop breakpoint
"""
from __future__ import annotations

import datetime
import textwrap
from typing import Any

from app.agents.state import AgentState
from app.agents.tools import web_search_tool, code_executor_tool, quality_evaluator_tool, website_generator_tool


# ── Helpers ────────────────────────────────────────────────────

def _now() -> str:
    return datetime.datetime.now().strftime("%H:%M:%S")

def _messages(state: AgentState) -> list:
    return list(state.get("messages") or [])

def _history(state: AgentState) -> list:
    return list(state.get("step_history") or [])

def _add_history(state: AgentState, node: str, summary: str) -> list:
    hist = _history(state)
    hist.append({"node": node, "summary": summary, "timestamp": _now()})
    return hist

def _add_msg(messages: list, role: str, content: str) -> None:
    messages.append({"role": role, "content": content})


# ── Nodes ──────────────────────────────────────────────────────

def supervisor_node(state: AgentState) -> dict:
    """
    Supervisor Agent — inspect state and decide which node to invoke next.
    Routing priority: research → code → review → approval → END
    """
    task     = state.get("task", "")
    research = state.get("research_data")
    code     = state.get("code_output")
    score    = state.get("review_score")
    approved = state.get("approved")
    needs_ok = state.get("requires_approval", False)

    # Normalization & Classification
    task_type = state.get("task_type")
    normalized_task = state.get("normalized_task")

    if not task_type:
        q = task.lower().strip()
        
        # Categorize
        if any(w in q for w in ["shopping", "ecommerce", "e-commerce", "store", "amazon", "flipkart", "marketplace", "retail", "fashion"]):
            task_type = "ecommerce"
        elif "portfolio" in q:
            task_type = "portfolio"
        elif "dashboard" in q or "analytics" in q:
            task_type = "dashboard"
        elif "todo" in q or "to-do" in q or "checklist" in q:
            task_type = "todo"
        elif "calculator" in q:
            task_type = "calculator"
        elif "blog" in q:
            task_type = "blog"
        elif "landing page" in q:
            task_type = "landing_page"
        elif any(w in q for w in ["website", "web app", "clone"]):
            task_type = "generic_web"
        elif any(w in q for w in ["research", "analyze", "find"]):
            task_type = "research"
        else:
            task_type = "coding"

        # Neutralize branding & normalize
        norm = task
        if task_type == "ecommerce" and "clone" in q:
            norm = "Create an original e-commerce website with functional shopping features (neutral brand)."
        elif task_type == "portfolio":
            norm = "Create a professional portfolio website with sections for projects, skills, and contact."
        
        state["task_type"] = task_type
        state["normalized_task"] = norm

    task_type = state.get("task_type")
    normalized_task = state.get("normalized_task", task)

    if not research:
        next_node = "researcher"
        summary   = f"Dispatching Research Agent for: '{textwrap.shorten(task, 50)}'"
    elif not code and not state.get("artifacts"):
        next_node = "coder"
        summary   = "Dispatching Coding Agent — research context available."
    elif score is None:
        next_node = "reviewer"
        summary   = "Dispatching Reviewer Agent for reflection & quality scoring."
    elif not needs_ok and approved is None:
        next_node = "approval"
        summary   = "Quality gate passed — routing to Human-in-the-Loop breakpoint."
    else:
        next_node = "END"
        summary   = "All stages complete. Workflow finalised."

    msgs = _messages(state)
    _add_msg(msgs, "supervisor", f"[Supervisor] Routing → {next_node}")

    return {
        "next_node":       next_node,
        "task_type":       task_type,
        "normalized_task": normalized_task,
        "current_step":    f"Supervisor → {next_node}",
        "messages":        msgs,
        "step_history":    _add_history(state, "supervisor", summary),
    }


def research_node(state: AgentState) -> dict:
    """Research Agent — collects domain context via the web search tool."""
    task_type = state.get("task_type", "")
    task      = state.get("normalized_task") or state.get("task", "")
    
    # Pass task_type to research tool to get relevant context
    result = web_search_tool(task, task_type)

    msgs = _messages(state)
    _add_msg(msgs, "researcher", f"[Research Agent]\n{result}")

    summary = f"Gathered {len(result)} chars of domain context."
    return {
        "research_data": result,
        "current_step":  "Research Agent — done",
        "messages":      msgs,
        "step_history":  _add_history(state, "researcher", summary),
    }


def coder_node(state: AgentState) -> dict:
    """
    Coding Agent — synthesise a Python solution from task + research context.
    Incorporates reviewer / human feedback on revision rounds.
    """
    task      = state.get("normalized_task") or state.get("task", "")
    task_type = state.get("task_type", "")
    research  = state.get("research_data", "")
    feedback  = state.get("human_feedback") or state.get("review_feedback") or ""
    iteration = state.get("iteration_count", 0)

    is_web = task_type in ["ecommerce", "portfolio", "dashboard", "todo", "calculator", "blog", "landing_page", "generic_web"]

    if is_web:
        artifacts = website_generator_tool(task, feedback, task_type)
        
        msgs = _messages(state)
        _add_msg(
            msgs, "coder",
            f"[Coding Agent] Iteration {iteration + 1} — Generated Website Artifacts"
        )
        summary = f"Generated website artifacts (iteration {iteration + 1})."
        
        return {
            "artifacts":    artifacts,
            "code_output":  None,
            "current_step": f"Coding Agent — iteration {iteration + 1} done",
            "messages":     msgs,
            "step_history": _add_history(state, "coder", summary),
        }
    else:
        # Standard generic Python code generation
        feedback_block = (
            f"\n# Revision note (iteration {iteration + 1}): {feedback}" if feedback else ""
        )

        code = textwrap.dedent(f"""\
            # ── LangGraph Agentic Workflow Solution ───────────────────────
            # Task      : {task}
            # Iteration : {iteration + 1}
            # Agent     : CoderAgent  (LangGraph node){feedback_block}
            # ─────────────────────────────────────────────────────────────

            from __future__ import annotations
            from typing import Any
            import json

            CONTEXT = \"\"\"{textwrap.shorten(research, 120, placeholder=' ...')}\"\"\"


            def build_agent_response(query: str, iteration: int = {iteration + 1}) -> dict[str, Any]:
                \"\"\"
                Core solution function generated by the Coding Agent.
                Constructs a structured result aligned with the agentic task.
                \"\"\"
                print(f"[CoderAgent] Processing query: {{query[:60]}}")
                print(f"[CoderAgent] Using context   : {{CONTEXT[:80]}}")

                return {{
                    "status":    "success",
                    "query":     query,
                    "iteration": iteration,
                    "agent":     "LangGraph CoderAgent",
                    "result":    f"Processed '{{query}}' with research context.",
                }}


            if __name__ == "__main__":
                output = build_agent_response("{textwrap.shorten(task, 40)}")
                print(json.dumps(output, indent=2))
        """)

        exec_result = code_executor_tool(code)

        msgs = _messages(state)
        _add_msg(
            msgs, "coder",
            f"[Coding Agent] Iteration {iteration + 1} — sandbox OK={exec_result['success']}\n"
            f"{exec_result['stdout']}"
        )

        summary = f"Generated solution (iteration {iteration + 1}). Sandbox success={exec_result['success']}."
        return {
            "code_output":  code,
            "artifacts":    None,
            "current_step": f"Coding Agent — iteration {iteration + 1} done",
            "messages":     msgs,
            "step_history": _add_history(state, "coder", summary),
        }


def reviewer_node(state: AgentState) -> dict:
    """
    Reviewer Agent — evaluates code quality and implements the reflection loop.
    Resets code_output to None if quality is below threshold (triggers re-coding).
    """
    task      = state.get("normalized_task") or state.get("task", "")
    task_type = state.get("task_type", "")
    research  = state.get("research_data", "")
    code      = state.get("code_output", "")
    artifacts = state.get("artifacts")
    iteration = state.get("iteration_count", 0) + 1
    max_iter  = state.get("max_iterations", 3)

    eval_res  = quality_evaluator_tool(task, research, code, artifacts, task_type)
    score     = eval_res["score"]
    passed    = eval_res["status"] == "PASS"
    fix_required = eval_res["fix_required"]
    
    # Construct concrete feedback for the Code Agent
    all_issues = (
        eval_res.get("issues", []) + 
        eval_res.get("html_errors", []) + 
        eval_res.get("css_errors", []) + 
        eval_res.get("js_errors", []) + 
        eval_res.get("missing_references", []) + 
        eval_res.get("runtime_errors", []) +
        eval_res.get("responsive_errors", [])
    )
    
    # Deduplicate while preserving order
    unique_issues = list(dict.fromkeys(all_issues))
    feedback = " · ".join(unique_issues) if unique_issues else "Website meets all premium visual and functional quality standards."

    msgs = _messages(state)
    
    if fix_required:
        log_msg = f"[Reviewer Agent] FAIL (Score: {score}/100) — Issues detected:\n- " + "\n- ".join(unique_issues)
    else:
        log_msg = f"[Reviewer Agent] PASS (Score: {score}/100) — {feedback}"
        
    _add_msg(msgs, "reviewer", log_msg)

    summary = f"Reflection score {score}/100. Status={eval_res['status']}."

    if fix_required and iteration < max_iter:
        # Loop back: reset code to force regeneration
        return {
            "review_score":    score,
            "review_feedback": f"Needs improvement: {feedback}",
            "code_output":     None,
            "artifacts":       None,
            "iteration_count": iteration,
            "current_step":    f"Reviewer — score {score}/100, re-routing to Coder",
            "messages":        msgs,
            "step_history":    _add_history(state, "reviewer", f"{summary} (reflection loop)"),
        }
        
    final_status = "failed" if fix_required else "running"

    return {
        "review_score":    score,
        "review_feedback": feedback,
        "iteration_count": iteration,
        "status":          final_status,
        "current_step":    f"Reviewer — approved {score}/100" if passed else f"Reviewer — max iterations reached ({score}/100)",
        "messages":        msgs,
        "step_history":    _add_history(state, "reviewer", summary),
    }


def human_approval_node(state: AgentState) -> dict:
    """
    Human-in-the-Loop Node — pauses execution and waits for explicit user decision.
    Three outcomes: pending (first visit), approved, or rejected (triggers revision).
    """
    approved       = state.get("approved")
    human_feedback = state.get("human_feedback")
    msgs           = _messages(state)

    if approved is None:
        # ── First entry: pause and surface to UI ──────────────
        _add_msg(msgs, "system",
                 "[HITL] Graph paused — awaiting human approval or feedback.")
        return {
            "requires_approval": True,
            "status":            "waiting_for_approval",
            "current_step":      "Awaiting human approval",
            "messages":          msgs,
            "step_history":      _add_history(state, "approval", "Paused for Human-in-the-Loop."),
        }

    if approved is True:
        # ── Approved ──────────────────────────────────────────
        _add_msg(msgs, "human",
                 f"[Human] Approved. Note: '{human_feedback or 'no additional comments'}'")
        return {
            "requires_approval": False,
            "status":            "completed",
            "current_step":      "Human approved — workflow complete",
            "messages":          msgs,
            "step_history":      _add_history(state, "approval", "Human APPROVED."),
        }

    # ── Rejected: clear outputs so coder regenerates ──────────
    _add_msg(msgs, "human",
             f"[Human] Revision requested. Feedback: '{human_feedback or 'please revise'}'")
    return {
        "requires_approval": False,
        "approved":          None,
        "code_output":       None,
        "artifacts":         None,
        "review_score":      None,
        "status":            "running",
        "current_step":      "Human rejected — re-routing to Coder",
        "messages":          msgs,
        "step_history":      _add_history(
            state, "approval",
            f"Human REJECTED with feedback: '{human_feedback}'."
        ),
    }
