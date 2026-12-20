# Requirements - Module 5: Signed Links and "First Click Wins"

## Goal

Fill in four functions in `links.py` to let the manager approve or reject expense claims through signed links that can't be forged, and ensure only the first decision is recorded even when two clicks arrive at the same moment.

## Functional Requirements

### FR1: Generate HMAC-SHA256 signatures
`sign(payload, key)` creates an HMAC-SHA256 signature of the payload string (as UTF-8 bytes) using the secret key, and returns it as 64 lowercase hexadecimal characters.

**Test:** The test `test_the_signature_is_hmac_sha256_in_hex` confirms that signing `"EXP-0035.approve.1800172800"` with a 32-byte key produces the expected 64-character hex string, that different inputs or keys produce different signatures, and that every character is a hex digit.

### FR2: Create signed tokens
`make_token(claim_id, decision, expires_at, key)` builds a token in the form `claim_id.decision.expires_at.signature`, where the signature is the HMAC-SHA256 (from `sign()`) of the first three parts joined by dots.

**Test:** The test `test_a_good_link_works` confirms that the token has exactly four dot-separated parts and that `check_token()` accepts it.

### FR3: Validate tokens
`check_token(token, key, now)` validates a token's form, signature, and expiry. It returns a tuple `(outcome, claim_id, decision)`:
- `"invalid"` (with empty strings for claim_id and decision) if the token has the wrong form, a mismatched signature, or was signed with a different key
- `"expired"` (with the parsed claim_id and decision) if `now >= expires_at`
- `"ok"` (with the parsed claim_id and decision) if everything is valid

The function checks structure first (four parts; claim ID matches `EXP-\d+`; decision is `approve` or `reject`; expiry is 1-12 digits; signature is 64 hex chars), then compares signatures with `hmac.compare_digest()` to prevent timing attacks.

**Test:** The tests `test_a_changed_letter_is_refused`, `test_a_link_signed_with_another_key_is_refused`, `test_a_badly_formed_token_is_refused`, and `test_an_expired_link_is_refused` confirm that any altered character, wrong key, malformed input, or expired timestamp is caught.

### FR4: Record the first decision only
`record_decision(conn, claim_id, new_status)` updates the claim's status and sets `decided_by` to `'manager'` only if the claim's status is still `'manager_review'`. It returns `True` if the update changed a row (this click was first), or `False` if no row changed (already decided or claim missing).

The function uses one guarded UPDATE: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`. The WHERE clause ensures two simultaneous clicks serialize at the database, and only one succeeds. The function does not commit; `approvals.py` manages the transaction.

**Test:** The tests `test_the_first_click_records_the_decision`, `test_a_second_click_changes_nothing`, and `test_a_claim_that_is_not_waiting_is_never_changed` confirm that the first click records the decision, a second click returns False and changes nothing, and claims with any other status are never updated.

## Guardrails

### G1: Signatures prevent forgery
Every link carries an HMAC-SHA256 signature made with a secret key that only the desk holds. Changing any character in the claim ID, decision, or expiry breaks the signature, and `check_token()` returns `"invalid"`. An attacker without the key cannot forge a valid link.

**Enforced by:** `check_token()` rebuilds the payload from the first three parts of the token, computes the expected signature with `sign()`, and compares it to the token's signature using `hmac.compare_digest()`. A mismatch returns `"invalid"`.

### G2: Timing-safe signature comparison
Signatures are compared with `hmac.compare_digest()`, not `==`, so the comparison takes constant time. This prevents timing attacks where an attacker measures how long the comparison takes to guess the signature byte by byte.

**Enforced by:** The code uses `hmac.compare_digest(expected_sig, provided_sig)` in `check_token()`. This is explicit in the module rules and checked by code review.

### G3: Only the first decision counts
If the manager clicks Approve twice, or Approve and then Reject, only the first click records a decision. The second click changes nothing, even if both clicks arrive at the same moment.

**Enforced by:** `record_decision()` uses a single UPDATE with `WHERE claim_id = ? AND status = 'manager_review'`. The row count after the UPDATE tells whether the row was changed. SQLite's default serializable isolation ensures that two simultaneous UPDATEs execute one after the other; the second finds `status != 'manager_review'` and changes nothing.

### G4: The secret key never leaks
The key in `data/approval.key` is never printed, logged, or committed to version control.

**Enforced by:** The code in `links.py` only uses the key parameter for `hmac.new()`; it never prints or logs it. `data/approval.key` is already in `.gitignore`. The Finish checklist includes a grep check on staged files to confirm no key is being committed.

## Success Criteria

1. `uv run pytest tests/test_module5.py` passes all tests
2. `uv run pytest` passes every test from earlier modules
3. `uv run approvals.py list` shows a waiting claim with Approve and Reject links
4. `uv run approvals.py decide "<approve_link>"` prints "Decision recorded: approved"; running it again prints "Decision already recorded"
5. `uv run check.py` passes every line
