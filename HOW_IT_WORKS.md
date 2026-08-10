# How Agentic AI Studio Works

This document provides a detailed overview of the Agentic AI Studio project, explaining the LangGraph architecture, the agentic workflows, and showcasing the interactive user interface.

## 1. Project Overview

Agentic AI Studio is a robust, multi-agent AI system built on **LangGraph**. It demonstrates advanced agentic patterns, moving beyond simple conversational AI into autonomous task execution, self-correction, and state management.

The system is designed with a **FastAPI** backend to orchestrate the agent graph and a modern, glassmorphism-styled **Vanilla JS/CSS** frontend to visualize the execution in real-time.

---

## 2. The User Interface

The application features a premium, human-crafted dashboard that allows users to interact with and monitor the AI agents.

### Dark & Light Modes
The application supports a seamless dark and light mode, persisting user preferences.

**Dark Mode (Default):**
![Dark Mode Dashboard](assets/dark_mode_dashboard_1786372718771.png)

**Light Mode:**
![Light Mode Dashboard](assets/light_mode_dashboard_1786372728864.png)

The UI is divided into three main panels:
1. **Workflow Control (Left):** Where users input tasks or select predefined prompts. It displays real-time metrics like current state, iteration counts, and quality scores.
2. **Execution Graph (Center):** A live SVG visualization of the LangGraph `StateGraph`. Nodes pulse and change color as the execution routes through them.
3. **Output Stream (Right):** A tabbed interface showing real-time execution logs, generated code, and research context.

---

## 3. LangGraph Architecture & Workflow

The core engine is built using `langgraph.graph.StateGraph`. The graph maintains a shared state (`AgentState` TypedDict) that is passed between nodes.

### The Agent Nodes
1. **Supervisor Node (The Router):** Acts as the orchestrator. It inspects the current state and dynamically routes the flow to the appropriate worker agent (Researcher, Coder, Reviewer, or HITL).
2. **Researcher Node:** Simulates gathering domain knowledge via web search tools to provide context for the task.
3. **Coder Agent Node:** Synthesizes solutions based on the task. If a web project is requested (e.g., "shopping website"), it generates genuine web artifacts (`index.html`, `style.css`, `script.js`). Otherwise, it outputs a generic Python workflow script.
4. **Reviewer Node (Reflection Loop):** Implements the Reflection pattern. It evaluates the output's quality. For web artifacts, it verifies the existence of HTML/CSS/JS files, checks for requested features (like "Add to Cart" functionality), and evaluates responsiveness. If the score is below the threshold, it rejects the output and routes the graph *back* to the Coder Agent for a revision, establishing a self-correcting loop.
5. **Approval Node (Human-in-the-Loop):** A critical breakpoint that pauses autonomous execution to request human validation before finalizing the workflow.

### Workflow Execution in Action
When a task is submitted, the execution begins. You can see the logs streaming and the active node highlighted on the graph.

![Workflow Completed](assets/workflow_completed_final_1786372859475.png)

---

## 4. Key Agentic Patterns Demonstrated

### Human-in-the-Loop (HITL) Interruption
True autonomous systems require safety nets. LangGraph allows us to define interruption points. 
Before the workflow concludes, the `Approval Node` pauses the graph. The frontend detects this paused state and surfaces an interactive modal.

![HITL Approval Modal](assets/workflow_hitl_modal_1786372798523.png)

From this modal, a human user can:
- **Approve & Continue:** Resume the graph execution to completion.
- **Reject & Revise:** Provide specific feedback (e.g., "Add error handling") and force the graph to route back to the Coder Agent to incorporate the feedback.

### Reflection & Self-Correction
The `Reviewer Node` acts as an automated QA. If the Coder Agent produces suboptimal output, the Reviewer resets the `code_output` state and triggers an edge back to the Coder. This loop continues until a passing score is achieved or the maximum iterations (default: 3) are reached.

### Generated Artifacts & Live Preview
The agents generate structured outputs. For web projects, the CoderAgent creates discrete `index.html`, `style.css`, and `script.js` files, stored in the `AgentState` under the `artifacts` key.

**Code Output Tab with Sub-navigation:**
The UI dynamically detects artifacts and provides a tabbed interface to switch between the HTML, CSS, and JS components.
![Code Generation Tab](assets/workflow_code_tab_1786372890270.png)

**Interactive Website Preview:**
A "Preview" button allows users to immediately render the generated HTML/CSS/JS together in a safe, sandboxed iframe modal, enabling rapid visual verification without leaving the studio.

**Research Context Tab:**
![Research Context Tab](assets/workflow_research_tab_1786372903699.png)

---

## 5. State Persistence & Time Travel

The project utilizes LangGraph's `MemorySaver` checkpointer. 
Every time a node finishes executing, a snapshot of the `AgentState` is saved. This enables advanced debugging and auditing capabilities.

By clicking the **Inspector** button in the header, users can access the **State Inspector Modal**.

![State Inspector](assets/state_inspector_view_1786372914751.png)

This inspector allows users to "time-travel" by clicking through the timeline of checkpoints on the left, viewing the exact JSON state payload at that specific step in the workflow execution.

---

## Conclusion
Agentic AI Studio provides a comprehensive blueprint for building, visualizing, and controlling complex multi-agent LLM systems using LangGraph. It successfully marries robust backend orchestration with a highly polished, interactive user experience.
