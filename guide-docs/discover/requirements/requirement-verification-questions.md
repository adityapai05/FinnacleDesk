# Requirements Verification Questions: Module 3b

## Question 1: Staff ID detection pattern
When checking for other employees' staff IDs, should the guard match:
- A. Only the exact format `E` followed by 3 digits (E012, e012)
- B. `E` followed by any number of digits (E12, E0123)
- C. Only patterns in the given examples (E012, E013, E017)
- D. Other (please describe)

**Recommended:** A
**Why:** The tests show E012, e012, E013, and the asker is E017, suggesting a standard 3-digit format.

[Answer]: A

---

## Question 2: Multiple staff IDs in one message
If a message mentions multiple staff IDs, for example "Compare E012's claims with E015's", should the guard:
- A. Refuse if ANY mentioned ID is not the asker's
- B. Refuse only if ALL mentioned IDs are not the asker's
- C. Count how many are different and refuse if more than half
- D. Other (please describe)

**Recommended:** A
**Why:** The guardrail says "a question about another employee's claims is refused", so any other ID triggers refusal.

[Answer]: A

---

## Question 3: LangGraph state structure
The agent's state should include:
- A. Only: conversation (list of Content), reply (str), steps (list), and counters
- B. Also: session and asker_id passed separately
- C. Also: the full tool catalog
- D. Other (please describe)

**Recommended:** A
**Why:** LangGraph state is a typed dict. The session and asker_id can be captured in closures in the step functions.

[Answer]: D. The conversation, the counters, the steps, the tool results and the reply. Everything answer() must return is built up step by step, so nothing is lost or out of order.

---

## Question 4: Stopping at the AI call limit
When the agent reaches 4 AI calls without a final answer, should it:
- A. Return the last model response text even if empty, with the steps it completed
- B. Return a fixed message like "I need more steps to answer this"
- C. Raise an error
- D. Other (please describe)

**Recommended:** A
**Why:** The test expects `result["reply"]` to exist and checks `result["ai_calls"] <= 4`. Returning what was done lets the desk decide what to tell the user.

[Answer]:D. Stop, even if there is no reply yet. The given handler.py turns an empty reply into 'Please contact the Finance team'.

---

## Question 5: Tool call errors
If a tool call fails (raises an exception), should the agent:
- A. Pass the error back to the model in the tool_reply, so it can try another tool or answer from what it has
- B. Stop immediately and return the error to the desk
- C. Skip that tool and continue
- D. Other (please describe)

**Recommended:** A
**Why:** `model_tools.tool_reply()` accepts `(call, result_or_error)` and wraps errors, so the model sees them and can recover.

[Answer]: A. Tell the model. The given tool_reply() and tool_step() already handle a failed tool.

---

## Question 6: Routing edge logic
The edge that decides where to go after the model step should route to the tool step when:
- A. The model asked for tools AND ai_calls < MAX_AI_CALLS
- B. The model asked for tools, regardless of call count (the model step enforces the limit)
- C. The model asked for tools AND no error has occurred
- D. Other (please describe)

**Recommended:** A
**Why:** The routing edge checks both conditions: tools requested and room for another AI call after the tool step runs.

[Answer]: A

---

## Assumptions

1. **Case-insensitive matching:** Staff IDs are case-insensitive (E012 and e012 are the same).
2. **Refusal wording:** The guard's title and reason should be plain and brief, something like "Cannot access other employees' data" with a reason that names the detected ID.

Use this wording:
"Title 'Only your own claims', reason 'You can only see your own expense claims. Other employees' claims are private.' Don't repeat the other person's ID."

3. **LangGraph version:** We use langgraph 1.2.16 as pinned, which has `StateGraph` with typed state via `TypedDict`.
4. **Model call signature:** `call_model(contents, tools)` is async and returns a dict with keys: content, text, tool_calls, usage_metadata, seconds.
5. **Tool call signature:** `call_tool(session, name, arguments, asker_id)` is async and returns the tool's result or raises an exception.
6. **Steps order:** The agent appends to `state["steps"]` in each node as the work happens, so they are naturally in order.
