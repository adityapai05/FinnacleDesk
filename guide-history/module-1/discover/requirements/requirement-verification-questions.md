# Requirements Verification Questions - Module 1

Please answer each question to help me write the requirements document.

---

## Question 1: Retry behavior on transient failures
When Gemini returns a temporary error (like "503 The model is overloaded"), how should the retry waiting work?

**Options:**
- A. Wait 1 second before retry #1, 2 seconds before retry #2, 4 seconds before retry #3
- B. Wait 1 second before each retry (fixed delay)
- C. Wait exponentially: minimum 1 second, maximum 4 seconds, using tenacity's wait_exponential with multiplier=1 **(Recommended - follows the task rules and handles varying server load gracefully)**
- D. Other (please describe)

[Answer]: C

---

## Question 2: Token count source of truth
The docstring says to read token counts from `usage_metadata` with fields `prompt_token_count`, `candidates_token_count`, and `total_token_count`. Should the function validate that these fields exist before returning them?

**Options:**
- A. Yes, check that all three fields are present and are numbers; raise an error if missing
- B. No, assume they are always present (Gemini's API contract guarantees them)
- C. Use a default of 0 if any field is missing **(Recommended - defensive but won't break LangSmith cost tracking with invalid data)**
- D. Other (please describe)

[Answer]: C

---

## Question 3: Empty or missing reply text
If Gemini returns a response but the `text` field is empty or missing, what should `call_gemini()` return?

**Options:**
- A. Return an empty string "" for the reply field **(Recommended - lets handler.py decide how to handle it, matches the docstring)**
- B. Raise GeminiAPIError("No response text from Gemini")
- C. Return a placeholder message like "(No response)"
- D. Other (please describe)

[Answer]: A

---

## Question 4: Which exceptions should trigger a retry?
Not all errors from Gemini should be retried (for example, an invalid API key won't fix itself). Which errors should cause a retry?

**Options:**
- A. Retry all exceptions (RuntimeError, network errors, timeouts, everything)
- B. Retry only exceptions that contain "503", "429", "500", or "overload" in their message
- C. Retry any exception, but let tenacity's retry decorator handle it generically **(Recommended - simple, and the 3-attempt limit prevents infinite loops)**
- D. Other (please describe)

[Answer]: C

---

## Question 5: What message should GeminiAPIError contain after 3 failures?
After all 3 attempts fail, we raise `GeminiAPIError`. What should the message say?

**Options:**
- A. "Gemini API failed after 3 attempts" (simple, no details)
- B. Include the last error message, e.g. "Gemini API failed after 3 attempts: 503 The model is overloaded" **(Recommended - helps debugging while staying user-friendly)**
- C. Just "API error" (minimal)
- D. Other (please describe)

[Answer]: B

---

## Assumptions
I'm making these assumptions based on the task description and existing code:

1. **The `@traceable` decorator stays unchanged** - it's part of the given code and sends token data to LangSmith.
2. **Only `gemini_client.py` will be modified** - the handler, tests, and other given files remain as-is.
3. **The function will measure total duration including all retry attempts** - the docstring says "the seconds the call took, including any retries."
4. **The API key comes from the GEMINI_API_KEY environment variable** - already set up in `.env`.
5. **We use the given MODEL_NAME constant** - no need to make it configurable for Module 1.
6. **The tenacity library is already in pyproject.toml** - I checked and it's listed in dependencies.

Do these assumptions match your understanding? Please confirm or correct any that need adjustment.
