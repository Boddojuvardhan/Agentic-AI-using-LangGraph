from typing import TypedDict, List, Dict, Any, Optional

class AgentState(TypedDict):
    """
    TypedDict schema representing the shared graph state across all nodes in LangGraph.
    """
    task: str
    normalized_task: Optional[str]
    task_type: Optional[str]
    messages: List[Dict[str, Any]]
    next_node: str
    research_data: Optional[str]
    code_output: Optional[str]
    artifacts: Optional[Dict[str, str]]
    review_score: Optional[int]
    review_feedback: Optional[str]
    iteration_count: int
    max_iterations: int
    requires_approval: bool
    approved: Optional[bool]
    human_feedback: Optional[str]
    current_step: str
    step_history: List[Dict[str, Any]]
    status: str  # "running", "paused", "completed", "error"
