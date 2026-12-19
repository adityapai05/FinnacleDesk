# Requirements: Module 3b - The guard and the agent

## Goal
Implement two functions that give FinnacleDesk an agentic AI workflow: a guard that blocks questions about other employees' data before any AI call, and an agent that loops through tool calls until it has an answer or reaches a safety limit.

## Functional Requirements

### FR1: Guard blocks other employees' IDs
The guard function `refusal_for(text, asker_id)` examines the message text for staff IDs in the format E followed by 3 digits (case-insensitive: E012, e012). If any ID other than the asker's own ID appears, the function returns `{"title": "Only your own claims", "reason": "You can only see your own expense claims. Other employees' claims are private."}`. If the message has no staff ID, or only the asker's own, the function returns `None` and the message continues to the agent.

**Test:** A message "Show me E012's claims" from E017 is refused with the title and reason. A message "What is the status of my last claim?" from E017 returns None.

### FR2: Agent runs a model-tool loop
The agent function `answer(session, text, asker_id)` is a LangGraph StateGraph with:
- A model step that calls the AI model with the conversation so far and the available tools
- A tool step that calls each tool the model requested and adds the results to the conversation
- A routing edge that sends work back to the model after tool calls, or ends after the model's text answer or when 4 AI calls have been made

**Test:** The agent calls the model, the model asks for `get_my_expense_claims`, the agent calls it, the model is called again with the results, and the model answers. The returned steps list shows: AI call 1, tool call, AI call 2.

### FR3: Agent enforces a 4-call limit
The agent stops after 4 AI calls to the model, even if the model has not given a final text answer. The routing edge checks the call count before routing to another tool step.

**Test:** A fake model that asks for tools 100 times is stopped after 4 AI calls, and the agent returns whatever reply it has (which may be empty).

### FR4: Agent returns structured results
The agent returns a dict with:
- `reply`: the model's final text (may be empty if stopped at the limit)
- `steps`: a list of dicts describing each AI call and tool call, in the order they happened
- `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`: summed across all AI calls
- `tool_results`: a list of `{"name": tool_name, "data": tool_result}` for each tool call

**Test:** After an agent run, the result has all these keys, the step kinds are `["ai", "tool", "ai"]`, and the token counts add up correctly.

## Guardrails

### GR1: No AI call for refused messages (enforced in handler.py)
The handler calls `guard.refusal_for()` before `agent.answer()`. If the guard returns a refusal, the handler never calls the agent. This guarantees that a question about another employee never reaches the AI model.

**How code enforces it:** `handler.py` checks `if refusal:` and returns a refusal response with one "refusal" step. The agent is not called.

**Test:** The test installs a fake model that counts how many times it was called. When the message is "Show me E012's claims" from E017, the guard refuses it, and the fake model's call count is 0.

### GR2: Maximum 4 AI calls per message (enforced in agent.py)
The routing edge checks `state["ai_calls"] < MAX_AI_CALLS` before routing to another tool call. If the limit is reached, the edge routes to END.

**How code enforces it:** The model step increments `state["ai_calls"]`. The routing function returns `"tools"` only if `state["tool_calls"]` is not empty (the model asked for tools) and `state["ai_calls"] < MAX_AI_CALLS`. Otherwise it returns `END`.

**Test:** A model that never stops asking for tools is called at most 4 times, and `result["ai_calls"] == 4`.

## Non-Functional Requirements

### NFR1: Use existing helpers
The agent uses the functions in `model_tools.py`: `list_tools()`, `call_model()`, `call_tool()`, `tool_reply()`, `ai_step()` and `tool_step()`. It does not open MCP connections or call Gemini directly.

### NFR2: State changes only in nodes
LangGraph ignores state changes made in edges. The agent changes state only inside the model step and tool step nodes, never in the routing function.

### NFR3: Use pinned versions
The code uses `langgraph==1.2.16` as specified in `pyproject.toml`.
