# Execution Plan: Module 4

## Files to Change

### `claim_rules.py`
Fill in the `decide_claim()` function body. This is the only application code file I will change.

**What I will add:**
1. A helper function `_normalize_vendor(vendor: str) -> str` that strips leading/trailing spaces, collapses internal spaces to one, and converts to uppercase
2. Parse the expense_date string to a `datetime.date` object
3. Build a set of (normalized_vendor, expense_date) pairs from `earlier_claims` for fast duplicate lookup
4. Check FIN-001: look up the meal limit for the grade, compare the amount, record the check
5. Check FIN-003: calculate the claim's age in days, compare to `max_age_days`, record the check
6. Check FIN-008: look up (normalized_vendor, expense_date) in the duplicate set, record the check
7. Determine the decision and decided_by based on which checks passed
8. Return the dict with decision, decided_by, and checks

## Tests I Will Run

1. `uv run pytest tests/test_module4.py` — all 11 tests in the locked test file must pass
2. `uv run pytest` — all tests from earlier modules must still pass
3. `uv run check.py` — linting and type checking must pass
4. Integration test: `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012` must approve the claim automatically with AUTO-001

## What I Will Not Do

- Change any other file: the given files (`claim_decision.py`, `receipt_reader.py`, etc.) are locked
- Change `tests/test_module4.py`: it's a locked test file
- Add AI calls, file I/O, or database queries inside `decide_claim()`: the function stays pure
- Add extra features beyond the three rules: this module's scope is FIN-001, FIN-003, and FIN-008 only
