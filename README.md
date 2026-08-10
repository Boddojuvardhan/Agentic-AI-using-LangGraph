# Agentic AI Studio

Agentic AI Studio is an educational, interactive platform demonstrating how to orchestrate multi-agent workflows using **LangGraph** and **FastAPI**. It allows you to enter a natural-language task (such as *"Create a shopping website"*) and watch as an autonomous team of AI agents collaborate, research, code, evaluate, and revise the output before presenting it to you for final human approval.

## 1. What is Agentic AI?
Agentic AI refers to artificial intelligence systems designed to act autonomously to achieve complex goals. Rather than simply answering a single prompt, an "agent" can break down a problem, utilize tools (like web search or code execution), evaluate its own work, and iteratively improve the solution without constant human hand-holding.

## 2. What is LangGraph?
LangGraph is a framework for building stateful, multi-actor applications with LLMs. It allows developers to define workflows as directed graphs where nodes are agents (or functions) and edges are conditional logic. LangGraph provides built-in mechanisms for state management, persistence (checkpointing), and Human-in-the-Loop (HITL) breakpoints.

## 3. What is Agentic AI Studio?
This project is a complete, demo-ready implementation of a multi-agent software development lifecycle. It features a beautiful, dynamic UI where users can watch the LangGraph execution in real-time, inspect the underlying state, and interact with the generated code—including a live, sandboxed preview of generated web applications.

---

## 4. Architecture & Core Concepts

The workflow follows a standard, robust path:
`USER -> SUPERVISOR -> RESEARCHER -> CODER -> REVIEWER -> (REFLECTION LOOP) -> HITL -> END`

### The Agents (Nodes)
- **Supervisor (The Router):** Acts as the orchestrator. It normalizes the user's intent (e.g., neutralizing requests for "clones" into original designs), categorizes the task (e.g., `ecommerce`, `portfolio`), and routes it to the appropriate worker.
- **Researcher:** Uses web search tools to gather domain-specific context (e.g., fetching UI/UX best practices for shopping carts if the task is an e-commerce site).
- **Coder:** Synthesizes the solution based on the task and research context. For web development tasks, it generates discrete `index.html`, `style.css`, and `script.js` artifacts.
- **Reviewer:** Evaluates the generated output against strict, task-specific criteria. For example, it ensures e-commerce sites have functional "Add to Cart" buttons and responsive layouts.

### Advanced LangGraph Patterns
- **Reflection Loop:** If the Reviewer gives the code a failing score (under 70/100), the graph automatically routes *back* to the Coder for revision, passing along specific feedback. This loop continues until the code passes or hits the `MAX_ITERATIONS` limit.
- **Human-in-the-Loop (HITL):** Once autonomous execution passes the quality gate, execution is paused. The user must explicitly approve the final artifacts or reject them with feedback (which sends the graph back to the Coder).
- **Checkpointing:** LangGraph persists the state at every node transition. This enables the "State Inspector" UI, allowing you to debug the graph memory at any step.

---

## 5. Mock Mode vs. Real LLM Mode
The Studio is designed to be highly reliable for demonstrations.
- **Mock Mode (Default):** Runs deterministically without any API keys. Agents utilize robust generator tools to produce actual, functional web templates and evaluate them via strict programmatic rules.
- **Real LLM Mode:** Can be enabled by injecting real LLM providers via environment variables, allowing the agents to dynamically generate entirely novel code via LangChain Core.

---

## 6. Website Artifact Generation & Preview
When the Supervisor detects a web-development intent, the Coder generates actual, discrete artifacts (`index.html`, `style.css`, `script.js`) stored safely inside the `AgentState`. 
- **Code Tabs:** The UI detects these artifacts and provides an IDE-like tabbed interface.
- **Live Preview:** A sandboxed `iframe` merges the generated HTML, CSS, and JS, allowing you to instantly interact with the generated application without leaving the browser.

---

## 7. How to Run

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
2. **Start the FastAPI server:**
   ```bash
   python run.py
   ```
3. **Open the Studio:** Navigate to `http://localhost:8000` in your web browser.

---

## 8. Example Prompts to Try
Try these prompts to see the specific task-routing and mock generation in action:
- *"Create a shopping website"* (Generates a fully functional e-commerce template with cart logic).
- *"Create an Amazon clone site"* (Demonstrates brand-neutralizing intent classification).
- *"Create a portfolio website"* (Generates a clean developer portfolio).
- *"Create a dashboard for sales analytics"* (Generates a responsive admin dashboard).
- *"Create a todo application"* (Generates a functional task manager).

---

## 9. Limitations
- **Mock Mode Constraints:** The default mock mode uses predefined functional templates. It will not generate entirely novel business logic beyond what is defined in the tools.
- **Execution Sandbox:** Python code generated by the agent is executed in a highly restricted, mocked namespace. It is not a true secure containerized sandbox. Do not expose this application directly to the public web without implementing proper Docker-based isolation for code execution.
