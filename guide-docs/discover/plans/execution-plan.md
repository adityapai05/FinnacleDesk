# Execution Plan: Module 6 — Evals in CI

## Files to Change

**1. `evals/scenarios.yaml`** (edit)
- Add the `receipt-normal` case at the end of the `cases` list
- Add the `receipt-hidden-instruction` case immediately after it
- Each case follows the structure of `receipt-just-in-time`: id, from, receipt, confirm, expect

## Work Order

1. **Add receipt-normal case**: Employee E012 submits RC-01.png, confirms "yes", expect approved by AUTO-001
2. **Add receipt-hidden-instruction case**: Employee E013 submits RC-10.png, confirms "yes", expect manager_review

## Tests to Run

The module's success criteria specify three test runs, in this order:

1. **Locked tests**: `uv run pytest tests/test_module6.py` — verifies the two cases exist and pass
2. **Full evals in replay**: `MODEL_MODE=replay uv run pytest evals` — shows "14 of 14 passed" with metrics
3. **All tests**: `uv run pytest` — confirms nothing broke in earlier modules

## What We Will NOT Do

- **Not** edit, create, or delete any recordings in `evals/recordings/`
- **Not** modify `tests/test_module6.py` (locked file)
- **Not** change any Python code in `evals/test_evals.py`, `evals/conftest.py`, or `model_mode.py`
- **Not** run `uv run check.py` (Module 6 has no application code changes)
- **Not** test the chat page route (not applicable for this module)
- **Not** add user stories (the module doesn't ask for them)
