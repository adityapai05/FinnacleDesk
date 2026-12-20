# Requirements: Module 4 — Claim Decision Logic

## Goal

Build `decide_claim()` in `claim_rules.py`: a pure Python function that checks three finance rules and decides whether a confirmed expense claim is approved, refused, or needs manager review. This function receives all data as arguments (no file reads, no database, no clock calls), which makes it easy to test and impossible for an AI model to manipulate.

## Functional Requirements

### FR1: Check meal limit by grade (FIN-001)
The function checks if the claim amount is at or under the meal limit for the employee's grade. The limits come from the `rules["meal_limit"]` dict: `{"1": 1500.0, "2": 2000.0, "3": 2500.0}`. If the grade is not in the dict (for example, an empty string), there is no known limit, so the claim goes to manager review. If the amount is at or under the limit, this check passes.

### FR2: Check the 30-day deadline (FIN-003)
The function checks if the expense date is at most `rules["max_age_days"]` calendar days old, counting from `today`. Parse the claim's `expense_date` string (format "YYYY-MM-DD") to a `date` object, calculate `(today - expense_date).days`, and check if it's <= 30. An expense exactly 30 days old passes; 31 days old fails and is refused with `decided_by` "FIN-003".

### FR3: Detect duplicates (FIN-008)
The function refuses a claim if an earlier claim has the same vendor and expense date. Build a set of (normalized_vendor, date) pairs from `earlier_claims` before checking. Normalize each vendor by stripping leading/trailing spaces, collapsing internal spaces to one, and converting to uppercase, so "Cafe  Aroma " matches "CAFE AROMA". Each duplicate check is then one set lookup. A duplicate is refused with `decided_by` "FIN-008".

### FR4: Return the decision
The function returns a dict: `{"decision": ..., "decided_by": ..., "checks": [...]}`.
- If FIN-008 finds a duplicate, return `("refused", "FIN-008")`.
- If FIN-003 finds the claim is too old, return `("refused", "FIN-003")`.
- If FIN-001 finds the amount over the limit or the grade has no known limit, return `("manager_review", "")`.
- If all three rules pass, return `("approved", "AUTO-001")`.

Check the rules in order: FIN-001, then FIN-003, then FIN-008. If FIN-008 and FIN-003 both fail, FIN-008 wins (the test confirms this).

### FR5: Record each check
Each check is a dict: `{"rule_id": "...", "name": "...", "checked": "...", "passed": True/False}`. The "checked" field is human-readable and says what was compared, such as "₹1,200 against limit ₹2,500 for grade 3" or "expense date 2026-11-08 is 31 days old, deadline is 30 days". All three checks go in the result, even if one fails early.

## Guardrails

**G1: Anything unclear goes to manager review, never to approval.**  
If the grade is not on the rule card, the claim goes to `"manager_review"` with `decided_by` "". The function never guesses or defaults to approval when a rule can't be checked.

**G2: No side effects.**  
The function is pure: it reads only its arguments and writes only its return value. No file I/O, no database calls, no `datetime.now()`. This makes it testable with controlled inputs and impossible for external data (like a receipt's printed text) to influence.

**G3: Dates are compared as date objects, never as strings.**  
Parse `expense_date` to a `datetime.date` before calculating age. String comparison would fail if the format changes or if dates are entered inconsistently.

**G4: Vendor comparison is case-insensitive and space-insensitive.**  
Normalize both the claim's vendor and each earlier claim's vendor the same way, so "CAFE AROMA", "Cafe Aroma", and "cafe  aroma " all match.

## How Each Requirement Will Be Tested

- **FR1 (meal limit)**: `test_exactly_at_the_meal_limit_passes`, `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`, `test_the_limit_depends_on_the_grade`, `test_no_known_limit_for_the_grade_goes_to_the_manager` check that amounts at or under the limit pass, amounts over go to manager review, and unknown grades go to manager review.

- **FR2 (deadline)**: `test_thirty_days_old_passes`, `test_thirty_one_days_old_is_refused_by_fin_003` check that 30 days passes and 31 days is refused with `decided_by` "FIN-003".

- **FR3 (duplicates)**: `test_a_duplicate_is_refused_by_fin_008`, `test_same_vendor_on_another_day_is_not_a_duplicate` check that the same vendor and date is a duplicate, but the same vendor on a different date is not.

- **FR4 (decision)**: `test_a_claim_that_passes_all_three_rules_is_approved` checks that all three passing returns `("approved", "AUTO-001")`. `test_a_duplicate_wins_over_the_deadline` checks rule precedence.

- **FR5 (checks)**: `test_each_check_says_what_was_compared` confirms that each check has a "checked" field with content and a boolean "passed" field.

- **Integration**: Running `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012` will file a real claim and confirm the desk approves it automatically with "AUTO-001".

- **Code quality**: `uv run check.py` runs linting and type checks on the implementation.
