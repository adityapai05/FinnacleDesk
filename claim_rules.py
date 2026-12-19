"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

import datetime
from datetime import date


def _normalize_vendor(vendor: str) -> str:
    """Normalize a vendor name: strip spaces, collapse internal spaces, uppercase."""
    return " ".join(vendor.split()).upper()


def decide_claim(claim: dict, rules: dict, earlier_claims: list[dict], today: date) -> dict:
    """Decide one confirmed claim with three rules.

    claim: employee_id, grade (a text such as "3", or "" if unknown), vendor,
           expense_date (YYYY-MM-DD), amount (rupees, a number).
    rules: {"meal_limit": {"1": 1500.0, "2": 2000.0, "3": 2500.0}, "max_age_days": 30}
    earlier_claims: this employee's claims already on file, each with vendor and expense_date.
    today: the course's business date.

    The three rules, in this order:
    - FIN-001 meal limit: amount at or under the limit for the employee's grade passes.
    - FIN-003 deadline: an expense at most max_age_days old passes (30 days passes, 31 fails).
    - FIN-008 duplicate: refused if an earlier claim has the same vendor and date. Vendors match
      ignoring capitals and extra spaces ("Cafe  Aroma" is "CAFE AROMA"). Build a set of
      (vendor, date) pairs from earlier_claims, so each check is one lookup.

    Return {"decision": ..., "decided_by": ..., "checks": [...]}:
    - "refused" with decided_by "FIN-008" if a duplicate, else "FIN-003" if past the deadline;
    - "approved" with decided_by "AUTO-001" only if all three rules pass;
    - otherwise "manager_review" with decided_by "" (for example over the meal limit, or no
      limit known for the grade): anything not clearly fine goes to a person, never to approval.
    Each check is {"rule_id": ..., "name": ..., "checked": "<what was compared>", "passed": True/False}.
    """
    # Step 2: Parse the expense date
    expense_date = datetime.datetime.strptime(claim["expense_date"], "%Y-%m-%d").date()
    
    # Step 3: Build the duplicate detection set
    earlier_set = set()
    for earlier in earlier_claims:
        normalized = _normalize_vendor(earlier["vendor"])
        earlier_date = datetime.datetime.strptime(earlier["expense_date"], "%Y-%m-%d").date()
        earlier_set.add((normalized, earlier_date))
    
    checks = []
    
    # Step 4: Check FIN-001 (meal limit)
    meal_limit = rules["meal_limit"].get(claim["grade"])
    if meal_limit is None:
        fin001_passed = False
        fin001_checked = f"grade '{claim['grade']}' has no known limit"
    else:
        fin001_passed = claim["amount"] <= meal_limit
        fin001_checked = f"₹{claim['amount']:,.2f} against limit ₹{meal_limit:,.2f} for grade {claim['grade']}"
    
    checks.append({
        "rule_id": "FIN-001",
        "name": "Meal limit for grade",
        "checked": fin001_checked,
        "passed": fin001_passed
    })
    
    # Step 5: Check FIN-003 (deadline)
    age_days = (today - expense_date).days
    max_age = rules["max_age_days"]
    fin003_passed = age_days <= max_age
    fin003_checked = f"expense date {expense_date} is {age_days} days old, deadline is {max_age} days"
    
    checks.append({
        "rule_id": "FIN-003",
        "name": "Claim age within deadline",
        "checked": fin003_checked,
        "passed": fin003_passed
    })
    
    # Step 6: Check FIN-008 (duplicate)
    normalized_vendor = _normalize_vendor(claim["vendor"])
    is_duplicate = (normalized_vendor, expense_date) in earlier_set
    fin008_passed = not is_duplicate
    fin008_checked = f"vendor '{claim['vendor']}' on {expense_date}: {'duplicate found' if is_duplicate else 'no duplicate'}"
    
    checks.append({
        "rule_id": "FIN-008",
        "name": "No duplicate claim",
        "checked": fin008_checked,
        "passed": fin008_passed
    })
    
    # Step 7: Determine the decision
    if not fin008_passed:
        return {"decision": "refused", "decided_by": "FIN-008", "checks": checks}
    elif not fin003_passed:
        return {"decision": "refused", "decided_by": "FIN-003", "checks": checks}
    elif not fin001_passed:
        return {"decision": "manager_review", "decided_by": "", "checks": checks}
    else:
        return {"decision": "approved", "decided_by": "AUTO-001", "checks": checks}
