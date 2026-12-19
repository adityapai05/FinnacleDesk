# Execution Plan: Module 3b

## Files to change

### 1. `guard.py`
Fill in `refusal_for(text, asker_id)`:
- Use a regex to find all staff IDs in the text: the pattern `E\d{3}` (case-insensitive)
- Check if any found ID is different from `asker_id` (case-insensitive comparison)
- If yes, return `{"title": "Only your own claims", "reason": "You can only see your own expense claims. Other employees' claims are private."}`
- If no other IDs found, return `None`

### 2. `agent.py`
Fill in `answer(session, text, asker_id)` with a LangGraph StateGraph:

**State:** A TypedDict with:
- `conversation`: list of `types.Content` objects (the full Gemini conversation)
- `reply`: str (the model's final text answer)
- `steps`: list of dicts (the "What I did" lines)
- `tool_results`: list of dicts (each tool's name and data)
- `ai_calls`: int (how many times the model was called)
- `input_tokens`, `output_tokens`, `total_tokens`: int (summed usage)

**Nodes:**
- `model_node`: calls `list_tools()` once to get the tool catalog, then calls `call_model(state["conversation"], tools)`, appends the model's Content to the conversation, extracts text/tool_calls, adds an AI step, increments counters, updates reply if the model gave text
- `tool_node`: for each tool call in the last model reply, calls `call_tool(session, name, args, asker_id)`, collects results (or exceptions), appends a tool step and tool result, adds `tool_reply(calls_and_results)` to the conversation

**Edges:**
- Start → `model_node`
- `model_node` → routing function: if the model asked for tools AND `ai_calls < MAX_AI_CALLS`, go to `tool_node`; else END
- `tool_node` → `model_node`

**Return:** Extract the state keys `reply`, `steps`, `ai_calls`, token counts, and `tool_results`

## Tests to write

No new test files. The locked test `tests/test_module3b.py` covers:
- Guard refuses other IDs, allows own ID or no ID
- Guard prevents AI calls for refused messages
- Agent calls model, then tool, then model again
- Agent stops at 4 AI calls
- Steps are in order
- Tokens add up
- Two messages in a row through the chat route

## What will NOT be done

- Conversation memory across messages (the full build has this)
- Asking the user questions when the model needs clarification
- An allow-list in YAML of which tools employees can use
- Tracing or logging beyond what the existing helpers already do

## Work breakdown

This is one unit of work: implement the guard function and the agent graph, then run all the tests and the success criteria checks.
