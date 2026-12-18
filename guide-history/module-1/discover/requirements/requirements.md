# Requirements - Module 1: Gemini API Call

## Goal
Implement `call_gemini(message_text, system_instruction)` to send a question to Google's Gemini API and return the answer with accurate token counts. The function must handle temporary API failures gracefully by retrying, and must report the actual costs (measured in tokens) that Gemini charges.

## Functional Requirements

### FR1: Call Gemini API with message and system instruction
The function calls `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))` to create a client, then uses `client.models.generate_content()` with:
- `model=MODEL_NAME` (the constant already defined in gemini_client.py)
- `contents=message_text` (the user's question)
- `config=types.GenerateContentConfig(system_instruction=system_instruction)` (tells Gemini how to behave)

**Test:** `test_it_sends_the_question_and_the_instruction` verifies the model, contents, and config are passed correctly.

### FR2: Return the reply text
The function returns a dict with a `reply` key containing the response's `text` field. If the text is missing or empty, return an empty string `""` so handler.py can decide how to handle it.

**Test:** `test_it_returns_the_answer` checks the reply matches Gemini's response text.

### FR3: Return real token counts from Gemini's usage_metadata
The function reads three values from the response's `usage_metadata`:
- `prompt_token_count` → returned as `input_tokens`
- `candidates_token_count` → returned as `output_tokens`  
- `total_token_count` → returned as `total_tokens`

If any field is missing, use 0 as a default to prevent breaking LangSmith's cost tracking.

**Test:** `test_it_returns_the_real_token_counts` verifies the token counts come from the response, not from made-up values.

### FR4: Return call duration in seconds
The function measures how long the entire call takes (from start to finish, including all retry attempts) and returns it as `duration` in seconds (a float or int).

**Test:** `test_it_reports_how_long_the_call_took` checks that duration is a number >= 0.

### FR5: Retry on failure, up to 3 attempts total
If the API call fails (any exception), retry it using tenacity's `@retry` decorator with:
- `stop_after_attempt(3)` - maximum 3 attempts in all
- `wait_exponential(multiplier=1, min=1, max=4)` - wait 1 second minimum, 4 seconds maximum, growing exponentially

This handles temporary issues like "503 The model is overloaded" or network hiccups.

**Test:** `test_a_failure_is_retried` verifies that one failure is followed by a successful retry.

### FR6: Raise GeminiAPIError after 3 failed attempts
If all 3 attempts fail, raise `GeminiAPIError` with a message that includes the last error: `"Gemini API failed after 3 attempts: <last error message>"`. handler.py catches this and shows a friendly message to the employee.

**Test:** `test_it_gives_up_after_three_attempts` verifies exactly 3 attempts are made before raising GeminiAPIError.

## Guardrails

### G1: API key never leaves the environment
The GEMINI_API_KEY is read from the `.env` file using `os.getenv("GEMINI_API_KEY")`. The key is never printed to logs, never written to any file, and never shown in error messages.

**Enforcement:** Code reads the key only in the `genai.Client(api_key=...)` call. The workflow's key-check command (`git diff --cached --name-only | xargs grep -lsE "AIza..."`) runs before every commit.

### G2: Token counts are real, never fabricated
LangSmith uses the token counts to calculate cost. Making up token values would give false cost reports. The function must read the counts from Gemini's response `usage_metadata`, using 0 as a fallback only if a field is genuinely missing.

**Enforcement:** Tests verify the returned counts match the response's `usage_metadata`. The code has no hardcoded token values.

### G3: The @traceable decorator stays unchanged
The existing `@traceable` line above `call_gemini()` sends call data to LangSmith. Removing or modifying it would break observability (the team wouldn't see which calls are slow or expensive).

**Enforcement:** Only the function body changes; the decorator and its parameters are given and must not be touched.

## What This Delivers
A working `call_gemini()` function that:
1. Sends a question to Gemini and returns its answer
2. Reports accurate token counts for cost tracking
3. Handles temporary failures by retrying up to 3 times
4. Raises a clear error if Gemini is unreachable after retries
5. Keeps the API key secure

This makes FinnacleDesk reliable (retries handle hiccups) and cost-aware (real token counts show what each conversation costs).
