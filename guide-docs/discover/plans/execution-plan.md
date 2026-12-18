# Execution Plan - Module 1: Gemini API Call

## Overview
This module fills the body of `call_gemini()` in `gemini_client.py`. All other files stay unchanged.

## Files to Change

### 1. `gemini_client.py`
**What:** Fill the body of the `call_gemini(message_text, system_instruction)` function (currently raises NotImplementedError).

**Why:** This is the only piece missing. The imports, constants, error class, and @traceable decorator are already in place.

**Changes:**
- Add a helper function decorated with `@retry` from tenacity to handle the retries
- Inside the helper: create the Gemini client, call `generate_content()`, extract the reply text and token counts
- In `call_gemini()`: record the start time, call the helper, calculate duration, return the dict with reply, usage_metadata, and duration
- If the helper fails after 3 retries, catch the tenacity RetryError and raise GeminiAPIError with the last error's message

## Tests to Run

### 1. `uv run pytest tests/test_module1.py`
Runs the locked test file with the fake Gemini client. All 6 non-live tests must pass:
- `test_it_returns_the_answer` - reply text
- `test_it_returns_the_real_token_counts` - token counts from usage_metadata
- `test_it_sends_the_question_and_the_instruction` - API call parameters
- `test_it_reports_how_long_the_call_took` - duration field
- `test_a_failure_is_retried` - one failure, then success
- `test_it_gives_up_after_three_attempts` - 3 attempts then GeminiAPIError

The live test (`test_live_gemini_answers`) is skipped unless RUN_LIVE=1.

### 2. `uv run ask.py "What is FinnacleDesk?" --as E012`
Calls the real Gemini API through handler.py. Must print a JSON response with:
- A non-empty reply
- Usage metadata with token counts > 0

### 3. `uv run check.py`
Runs all 7 setup checks. All must pass, including the new Gemini API check.

## What We Will NOT Do
- Change handler.py, main.py, ask.py, check.py, or any file in ui/
- Change the locked test file `tests/test_module1.py`
- Modify the `@traceable` decorator or its parameters
- Add new dependencies to pyproject.toml (tenacity is already there)
- Create configuration options for MODEL_NAME or retry settings (keep it simple for Module 1)

## Order of Work
1. Write the retry-decorated helper function
2. Write the main `call_gemini()` function body
3. Run pytest to verify the fake-Gemini tests pass
4. Run ask.py to verify the real Gemini call works
5. Run check.py to verify all setup checks pass
