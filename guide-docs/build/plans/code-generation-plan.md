# Code Generation Plan - Module 1: Gemini API Call

## File: gemini_client.py

### Step 1: Create the retry-decorated helper function
- [x] Write `_call_gemini_with_retry(message_text, system_instruction)` helper function
- [x] Add `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))` decorator
- [x] Inside the function:
  - Create the Gemini client: `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
  - Call the API: `response = client.models.generate_content(model=MODEL_NAME, contents=message_text, config=types.GenerateContentConfig(system_instruction=system_instruction))`
  - Extract reply text: `reply_text = getattr(response, "text", "")` (empty string if missing)
  - Extract usage metadata with defaults: get `prompt_token_count`, `candidates_token_count`, `total_token_count` from `response.usage_metadata`, using 0 if any field is missing
  - Return the response object (we'll process it in the main function)

### Step 2: Implement the main call_gemini() function body
- [x] Remove the `raise NotImplementedError(...)` line
- [x] Record start time: `start_time = time.time()`
- [x] Wrap the helper call in try/except to catch tenacity's RetryError
- [x] In the try block:
  - Call `response = _call_gemini_with_retry(message_text, system_instruction)`
  - Extract reply text: `reply_text = getattr(response, "text", "")`
  - Extract usage metadata with defaults from `response.usage_metadata`
  - Build the usage_metadata dict with keys: `input_tokens`, `output_tokens`, `total_tokens`
- [x] In the except block (catching Exception to handle RetryError and any other failures):
  - Extract the last exception message if available
  - Raise `GeminiAPIError(f"Gemini API failed after 3 attempts: {last_error_msg}")`
- [x] Calculate duration: `duration = time.time() - start_time`
- [x] Return the dict with `reply`, `usage_metadata`, and `duration`

### Step 3: Verify the implementation
- [x] Run `uv run pytest tests/test_module1.py` - all non-live tests must pass
- [x] Run `uv run ask.py "What is FinnacleDesk?" --as E012` - must show reply and token counts
- [x] Run `uv run check.py` - all checks must pass

## Why This Approach

**Helper function with retry decorator:** Tenacity's `@retry` decorator is cleaner than manually looping. It handles the exponential backoff and attempt counting for us. The helper does the actual API call, and tenacity retries it automatically on any exception.

**Token count extraction with defaults:** We use `getattr(response.usage_metadata, "prompt_token_count", 0)` pattern to safely get token counts. If Gemini's response is malformed (missing fields), we default to 0 instead of crashing. This keeps LangSmith's cost tracking working even if the API changes.

**Catching all exceptions in retry:** The student's answer to Question 4 was option C (retry any exception). This is simple and safe because we limit to 3 attempts. Network errors, timeouts, and 503 errors all get retried.

**Duration measurement wraps everything:** We start the timer before calling the helper, so the duration includes all retry waits. This gives an accurate picture of how long the user waited for an answer.
