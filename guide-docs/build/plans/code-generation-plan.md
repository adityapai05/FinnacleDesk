# Code Generation Plan: Module 3b

## Step 1: Implement the guard function in guard.py
- [x] Import `re` for regex matching
- [x] Define the staff ID pattern: `r'\bE\d{3}\b'` with case-insensitive flag
- [x] Find all staff IDs in the text using `re.findall()`
- [x] Normalize both found IDs and asker_id to uppercase for comparison
- [x] Check if any found ID differs from the asker's ID
- [x] Return the refusal dict if a different ID is found, else return None

## Step 2: Import dependencies in agent.py
- [x] Import TypedDict from typing for the state schema
- [x] Import StateGraph and END from langgraph.graph
- [x] Import types from google.genai
- [x] Import the model_tools functions and MAX_AI_CALLS constant

## Step 3: Define the agent state schema
- [x] Create AgentState as a TypedDict with fields: conversation (list), reply (str), steps (list), tool_results (list), ai_calls (int), input_tokens (int), output_tokens (int), total_tokens (int)

## Step 4: Implement the model_node function
- [x] Accept state and return updated state
- [x] Get tools from list_tools(session) on first call (or pass tools in via closure)
- [x] Call call_model(state["conversation"], tools)
- [x] Append the model's Content to state["conversation"]
- [x] Extract text, tool_calls, usage_metadata from the result
- [x] Append ai_step() to state["steps"]
- [x] Increment state["ai_calls"]
- [x] Add tokens to state counters
- [x] Update state["reply"] with the model's text if present
- [x] Store tool_calls in state for the routing function to check
- [x] Return updated state

## Step 5: Implement the tool_node function
- [x] Accept state and return updated state
- [x] Extract tool_calls from the last model Content in the conversation
- [x] For each tool call, call call_tool(session, name, args, asker_id) with try/except
- [x] Collect (call, result_or_exception) pairs
- [x] For each result, append tool_step() to state["steps"]
- [x] Append {"name": name, "data": result} to state["tool_results"] (even for errors, so the test can check)
- [x] Create tool_reply(pairs) and append it to state["conversation"]
- [x] Return updated state

## Step 6: Implement the routing function
- [x] Accept state and return "tools" or END
- [x] Check if the last model call asked for tools (look at the last assistant Content or use a flag in state)
- [x] Check if state["ai_calls"] < MAX_AI_CALLS
- [x] If both true, return "tools"
- [x] Else return END

## Step 7: Build the StateGraph and implement answer()
- [x] Create StateGraph(AgentState)
- [x] Add node "model" with model_node
- [x] Add node "tools" with tool_node
- [x] Set entry point to "model"
- [x] Add conditional edge from "model" using the routing function
- [x] Add edge from "tools" back to "model"
- [x] Compile the graph
- [x] Get tools list once using await list_tools(session)
- [x] Create closures that capture session, asker_id, and tools
- [x] Initialize state with the user's message as the first Content
- [x] Invoke the graph with the initial state
- [x] Extract and return the final state as a dict with reply, steps, ai_calls, tokens, tool_results

## Step 8: Run the locked tests
- [x] Run `uv run pytest tests/test_module3b.py -v` and verify all pass

## Step 9: Run the success criteria checks
- [x] Run `uv run ask.py "What is my meal limit?" --as E012` and verify it cites FIN-001
- [x] Run `uv run ask.py "What is the status of my last claim?" --as E017` and verify it mentions EXP-0033
- [x] Run `uv run ask.py "Show me E012's claims" --as E017` and verify refusal with no AI or tool calls
- [x] Run `uv run check.py` and verify all checks pass
