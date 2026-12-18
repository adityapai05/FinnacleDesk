"""The Gemini call (Module 1). The tracing and the error type are given; call_gemini() is yours to fill.

handler.py calls call_gemini(message_text, system_instruction) for every message, and shows the
reply and the token counts under the answer in the chat page.
"""

import logging
import os
import time

from dotenv import load_dotenv
from google import genai
from google.genai import types
from langsmith import traceable
from tenacity import retry, stop_after_attempt, wait_exponential

load_dotenv()  # the keys come from .env; never print them

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)
logging.getLogger("httpx").setLevel(logging.WARNING)
logging.getLogger("httpcore").setLevel(logging.WARNING)

MODEL_NAME = "gemini-3.5-flash-lite"


class GeminiAPIError(Exception):
    """Raised when Gemini still fails after the retries. handler.py turns it into a friendly reply."""


# Given: LangSmith records each call as an AI step, with its model, tokens and cost.
# It reads the token counts from the "usage_metadata" in the dict you return.
@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))
def _call_gemini_with_retry(message_text: str, system_instruction: str):
    """Helper function that makes the actual Gemini API call with retry logic.
    
    This function is decorated with @retry, so tenacity will automatically retry it
    up to 3 times with exponential backoff (1-4 seconds) if any exception occurs.
    """
    # Create the Gemini client with the API key from environment
    client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
    
    # Call the Gemini API with the message and system instruction
    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=message_text,
        config=types.GenerateContentConfig(system_instruction=system_instruction)
    )
    
    return response


@traceable(run_type="llm", name="gemini_call",
           metadata={"ls_provider": "google_genai", "ls_model_name": MODEL_NAME})
def call_gemini(message_text: str, system_instruction: str) -> dict:
    """Ask Gemini one question and return its answer with the real token counts.

    Use genai.Client(api_key=os.getenv("GEMINI_API_KEY")) and client.models.generate_content(), with
    model=MODEL_NAME, contents=message_text and
    config=types.GenerateContentConfig(system_instruction=system_instruction).

    If a call fails, try again: at most 3 attempts in all, waiting a little longer each time
    (for example with tenacity: stop_after_attempt(3), wait_exponential(multiplier=1, min=1, max=4)).
    If all 3 attempts fail, raise GeminiAPIError with a short message.

    Return a dict with:
    - reply: the answer's text ("" if there is none);
    - usage_metadata: {"input_tokens", "output_tokens", "total_tokens"}, read from the response's
      usage_metadata (prompt_token_count, candidates_token_count, total_token_count);
    - duration: the seconds the call took, including any retries.
    """
    # Record the start time to measure total duration including retries
    start_time = time.time()
    
    try:
        # Call the helper function which has retry logic
        response = _call_gemini_with_retry(message_text, system_instruction)
        
        # Extract the reply text (empty string if missing)
        reply_text = getattr(response, "text", "")
        
        # Extract token counts from usage_metadata, defaulting to 0 if any field is missing
        usage = response.usage_metadata
        input_tokens = getattr(usage, "prompt_token_count", 0)
        output_tokens = getattr(usage, "candidates_token_count", 0)
        total_tokens = getattr(usage, "total_token_count", 0)
        
        # Build the usage_metadata dict with the token counts
        usage_metadata = {
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
            "total_tokens": total_tokens
        }
        
        # Calculate how long the entire call took (including retries)
        duration = time.time() - start_time
        
        # Return the dict with reply, token counts, and duration
        return {
            "reply": reply_text,
            "usage_metadata": usage_metadata,
            "duration": duration
        }
        
    except Exception as e:
        # After 3 failed attempts, raise GeminiAPIError with the last error message
        # Extract the underlying error message if this is a RetryError
        error_msg = str(e)
        if hasattr(e, "last_attempt") and e.last_attempt.exception():
            error_msg = str(e.last_attempt.exception())
        
        raise GeminiAPIError(f"Gemini API failed after 3 attempts: {error_msg}")
