# Requirements Verification Questions - Module 5

## Question 1: Token parsing strictness
When `check_token()` encounters a token with the right number of dots but an invalid claim ID pattern (like "ABC-123" instead of "EXP-0035"), should it:

A. Return `("invalid", "", "")` immediately ✓ **Recommended**
B. Check the signature first, then return invalid if the claim ID pattern is wrong
C. Return the parsed claim_id anyway and let the caller decide
D. Other (please describe)

**Why A:** The docstring says the function checks "wrong form" including that "claim IDs look like EXP-0035". Rejecting malformed input early is clearer and safer.

[Answer]: A

---

## Question 2: Expiry boundary
When `now` equals `expires_at` exactly, the token should be:

A. Expired (at or after means expired) ✓ **Recommended**
B. Still valid (only after means expired)
C. Other (please describe)

**Why A:** The docstring says '"expired" (now is at or after the expiry)', and the test `test_an_expired_link_is_refused` confirms this by checking `NOW` against an expiry of `NOW`.

[Answer]: A

---

## Question 3: Database row count interpretation
In `record_decision()`, after the guarded UPDATE, if `cursor.rowcount` is 0, that means:

A. The claim was already decided (this click was not first) ✓ **Recommended**
B. The claim doesn't exist in the database
C. Either A or B; we return False for both
D. Other (please describe)

**Why C:** The WHERE clause requires both `claim_id = ?` AND `status = 'manager_review'`. A rowcount of 0 means neither matched, but the function's job is only to say "was this the first click?" — False covers both cases correctly.

[Answer]: C

---

## Question 4: Signature comparison timing
The requirement says to use `hmac.compare_digest` to avoid timing attacks. Should we also validate the token's structure (number of parts, format) before computing and comparing the signature?

A. Yes, check structure first, then compare signatures ✓ **Recommended**
B. No, compare signatures immediately on any input
C. Other (please describe)

**Why A:** If the token doesn't have four parts separated by dots, we can't even extract the parts to build the payload. Structural validation fails fast and is safe; timing attacks matter when comparing secrets, not when checking if a string has the right number of dots.

[Answer]: A

---

## Assumptions

1. **Claim ID pattern:** Based on the tests and existing code, claim IDs follow the pattern `EXP-` followed by digits (like `EXP-0035`). The function will check this pattern.

2. **Decision values:** The only valid decision values in a token are `"approve"` and `"reject"` (from the docstring and `approvals.py`'s `DECISIONS` dict).

3. **Expiry format:** The expiry in the token is a string of 1 to 12 digits representing seconds since 1970 (Unix timestamp), as shown in `TOKEN_PATTERN` in `approvals.py`.

4. **Signature format:** The signature is exactly 64 lowercase hexadecimal characters, as confirmed by the test `test_the_signature_is_hmac_sha256_in_hex`.

5. **Transaction handling:** `record_decision()` runs inside a transaction that `approvals.py` manages. The function doesn't call `BEGIN`, `COMMIT`, or `ROLLBACK`.

6. **Atomic update:** The guarded UPDATE is naturally atomic in SQLite; two simultaneous clicks will serialize at the database level, so exactly one will succeed.
