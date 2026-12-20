# Module 5 Audit Trail

## Start, 2026-12-20T05:00:07Z
**Student said:** "<role>

Act as a careful Python engineer pairing with me. I am a student learning how a person stays in charge of an AI system's decisions, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. In Module 4, claims that can't be approved automatically are marked for the manager's review. In this module the manager decides them, by opening an Approve or a Reject link and pressing Confirm.

Two things must be true, and both are enforced in code. A link can't be forged or altered: each one carries an HMAC-SHA256 signature made with a secret key that only the desk holds, so changing a single character breaks it. And only the first decision counts: if the manager clicks Approve twice, or Approve and then Reject, the second click changes nothing, even if both arrive at the same moment.

Those two pieces are mine: four functions in `links.py`.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `links.py`: the four empty functions, `sign()`, `make_token()`, `check_token()` and `record_decision()`. Their docstrings are the contract, including the token's exact form.

- `approvals.py`: holds the secret key in `data/approval.key`, stores each link's expiry, and calls your functions. Its commands `uv run approvals.py list` and `uv run approvals.py decide "<link>"` test the links from the terminal.

- `approval_pages.py`: the manager's pages, `/manager` and `/approve`.

- `tests/test_module5.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.

</given>

<task>

Fill in the four functions in `links.py`.

</task>

<rules>

- Use Python's `hmac` and `hashlib` modules for the signature, and compare signatures with `hmac.compare_digest`, never `==`, so the time taken doesn't reveal how much of a forged signature was right.

- "First click wins" is one guarded UPDATE whose WHERE clause includes `status = 'manager_review'`; its row count says whether this click was first. Don't read the status first and then write: two clicks at the same moment could both pass the read.

- `record_decision()` doesn't commit; `approvals.py` runs it inside its own transaction.

- Never print, log or commit the key. `data/approval.key` is already in `.gitignore`.

- Change only `links.py`.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module5.py` passes.

2. `uv run pytest` passes every test, including the earlier modules'.

3. `uv run approvals.py list` shows a waiting claim with an Approve and a Reject link (Sneha's RC-10, filed in Module 4's done checks). If the list is empty because you already decided that claim earlier in this module, don't file anything: quote the output you printed then. Only if no claim has been waiting at any point, file it first: `uv run ask.py --receipt receipts/RC-10.png --as E013`, then `uv run ask.py "Yes, file it" --as E013`.

4. `uv run approvals.py decide "<the Approve link>"` prints "Decision recorded: approved", and running it again prints "Decision already recorded".

5. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the four functions in `links.py`; suggest anything more at the end in one line instead of building it.

</how_we_work>"
**Done:** Read the module prompt, existing code and tests
**Decision:** Starting Module 5, moving to Requirements stage

## Requirements, 2026-12-20T05:08:22Z
**Student said:** "i have answered the questions"
**Done:** Wrote requirements.md with four functional requirements (FR1-FR4) and four guardrails (G1-G4)
**Decision:** Requirements document ready for approval

## Requirements Approval, 2026-12-20T05:12:36Z
**Student said:** "approvedd"
**Done:** Requirements approved
**Decision:** Moving to Execution Plan stage

## Execution Plan, 2026-12-20T05:14:17Z
**Student said:** "approved"
**Done:** Wrote execution-plan.md describing the four functions to fill in links.py and tests to run
**Decision:** Execution plan approved, moving to Code Generation Plan stage

## Code Generation Plan, 2026-12-20T05:16:12Z
**Student said:** "approved"
**Done:** Wrote code-generation-plan.md with 10 steps including imports, four function implementations, and test runs
**Decision:** Code generation plan approved, starting implementation

## Code and Test Run, 2026-12-20T05:19:03Z
**Student said:** "Please make sure guide-docs/guide-state.md and audit.md are up to date. Then run git add -A and check the staged files for keys with this one command, which prints file names only: git grep --cached -lE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_". Never open or search .env. If the command lists no files, show me the staged files, then commit with the message "Module 5: the manager decides"."
**Done:** Implemented all four functions in links.py; all tests passed (9 Module 5 tests, 59 total tests); approval commands work correctly; check.py passed 9/9; wrote test report
**Decision:** Code and test run complete, moving to Finish stage

## Finish, 2026-12-20T05:26:51Z

### What Was Delivered

Filled in four functions in `links.py`:

1. **`sign(payload, key)`** - Creates HMAC-SHA256 signature as 64 lowercase hex characters using `hmac.new(key, payload.encode('utf-8'), hashlib.sha256).hexdigest()`

2. **`make_token(claim_id, decision, expires_at, key)`** - Builds token in format `claim_id.decision.expires_at.signature` by constructing the payload and calling `sign()`

3. **`check_token(token, key, now)`** - Validates token structure (4 parts, claim ID pattern `EXP-\d+`, decision is approve/reject, expiry is 1-12 digits, signature is 64 hex chars), verifies signature using timing-safe `hmac.compare_digest()`, checks expiry, and returns `("ok"|"invalid"|"expired", claim_id, decision)`

4. **`record_decision(conn, claim_id, new_status)`** - Executes guarded UPDATE with `WHERE claim_id = ? AND status = 'manager_review'`, returns True if rowcount is 1 (first click), False if 0 (already decided or missing)

### Security Properties Verified

- **Link integrity:** HMAC-SHA256 signatures prevent forgery; changing any character breaks the signature
- **Timing safety:** Signatures compared with `hmac.compare_digest()` to prevent timing attacks
- **First click wins:** Guarded UPDATE ensures only the first decision is recorded, even with simultaneous clicks
- **Key protection:** Secret key never printed, logged, or committed

### Test Results

- Module 5 tests: 9 passed in 0.02s
- All tests: 59 passed in 23.86s (all earlier modules still work)
- Approval list: Shows waiting claim EXP-0034 with Approve and Reject links
- First decide: "Decision recorded: approved"
- Second decide: "Decision already recorded: approved. Nothing was changed."
- Project checks: 9/9 passed

### Files Changed

- `links.py` - Added imports (hmac, hashlib, re) and implemented four functions

### Commit Message

"Module 5: the manager decides"
