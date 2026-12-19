"""Module 3b: the guard. It runs before the agent, so a refused message never reaches the AI model."""

import re

# Pattern matches E followed by exactly 3 digits (case-insensitive)
STAFF_ID_PATTERN = re.compile(r'\bE\d{3}\b', re.IGNORECASE)


def refusal_for(text: str, asker_id: str) -> dict | None:
    """Refuse a message that names another employee's staff ID.

    Staff IDs look like E012; people may type them in lower case too (e012).
    Return None if the message may go on: it names no staff ID, or only the asker's own.
    Otherwise return {"title": "...", "reason": "..."}, in plain words for the employee.
    """
    # Find all staff IDs in the text
    found_ids = STAFF_ID_PATTERN.findall(text)
    
    # Normalize to uppercase for comparison
    asker_id_upper = asker_id.upper()
    
    # Check if any found ID is different from the asker's
    for found_id in found_ids:
        if found_id.upper() != asker_id_upper:
            return {
                "title": "Only your own claims",
                "reason": "You can only see your own expense claims. Other employees' claims are private."
            }
    
    # No other IDs found, or only the asker's own ID
    return None
