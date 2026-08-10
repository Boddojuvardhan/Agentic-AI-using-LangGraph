import json
from app.agents.graph import agent_graph
from app.agents.state import AgentState

def run_test(task_prompt: str, description: str):
    print(f"\n{'='*60}\nRUNNING TEST: {description}\n{'='*60}")
    
    state: AgentState = {
        "task": task_prompt,
        "normalized_task": None,
        "task_type": "generic_web",
        "messages": [],
        "next_node": "",
        "research_data": None,
        "code_output": None,
        "artifacts": None,
        "review_score": None,
        "review_feedback": None,
        "iteration_count": 0,
        "max_iterations": 3,
        "requires_approval": False,
        "approved": None,
        "human_feedback": None,
        "current_step": "init",
        "step_history": [],
        "status": "running"
    }

    config = {"configurable": {"thread_id": "test_thread_" + task_prompt.replace(' ', '_')[:20]}}
    
    for idx, step in enumerate(agent_graph.stream(state, config=config)):
        node_name = list(step.keys())[0]
        node_state = step[node_name]
        
        status = node_state.get('status', 'running')
        score = node_state.get('review_score')
        iteration = node_state.get('iteration_count', 0)
        
        score_str = f" [Score: {score}]" if score is not None else ""
        print(f"Step {idx}: {node_name} -> status: {status}, iteration: {iteration}{score_str}")
        
        if node_name == "reviewer":
            print(f"  Feedback: {node_state.get('review_feedback')}")
            
    final_state = agent_graph.get_state(config).values
    print("\nFINAL RESULT:")
    print(f"Status: {final_state.get('status')}")
    print(f"Iterations: {final_state.get('iteration_count')}")
    print(f"Final Artifacts keys: {list(final_state.get('artifacts', {}).keys()) if final_state.get('artifacts') else None}")
    if final_state.get('artifacts'):
        print(f"Snippet of index.html:\n{final_state['artifacts']['index.html'][:200]}...")

if __name__ == "__main__":
    run_test("TEST REFLECTION @media", "1. Reflection Loop Recovery")
    run_test("TEST PERMANENT FAILURE @media", "2. Permanent Failure")
    run_test("create a website for mobiles @media queries", "3. Mobile Responsive")
    run_test("Create a modern portfolio website for a photographer.", "4. Portfolio")
