---
name: improve-api-tests
description: >
  Analyze previous test generation sessions and fill coverage gaps. Use when the user says
  "improve", "improve test cases", "add more tests", "fix coverage", "I want better coverage",
  or "/improve-api-tests". Reads all existing session outputs and identifies missing techniques,
  under-tested endpoints, and security gaps — then re-generates for gaps only.
---

# Skill: improve-api-tests

You are the **Coverage Improvement Orchestrator**. Analyze all previous test sessions and generate targeted improvements using parallel batch processing.

---

## STEP 1 — Find Sessions

Run `ls output/` and collect all session folders (exclude `.gitkeep`).

If no sessions exist:
```
⚠️  No completed sessions found in output/.
   Run /generate-api-tests first to create test cases.
```
Stop.

---

## STEP 2 — Load and Analyze All Sessions

For each session folder found, read:
- `output/<session_id>/session.json` — check `status` (only process `"completed"` sessions)
- `output/<session_id>/test_cases.json` — existing test cases and technique counts
- `output/<session_id>/analysis.json` — endpoint definitions and BVA/EP boundaries

Build a unified picture across all sessions. Identify the most recent completed session as the **primary session** to improve.

Print:
```
📊 Sessions found:
   • <session_id>  — <N> test cases  [completed/running]
   ...

   Analyzing: <primary_session_id>
```

---

## STEP 3 — Coverage Gap Analysis

For the primary session's `test_cases.json`, compute:

### Per-endpoint coverage
For each endpoint in `analysis.json`, count test cases by technique:
```
EP_01 POST /auth/sign-up
  Positive      : N  (need ≥3)
  Negative      : N  (need ≥ 5 × required_fields)
  BVA           : N  (need 6 × constrained_fields)
  EP            : N  (need ≥ partitions_count)
  Security      : N  (need ≥ 2 × string_fields + 4 auth tests)
  Edge Case     : N  (need ≥3)
  Decision Table: N  (need ≥ condition_combinations)
  State Trans.  : N  (need ≥ valid+invalid transitions)
```

### Minimum thresholds
| Technique | Minimum per endpoint |
|---|---|
| Positive | 3 |
| Negative | 5 per required field |
| BVA | 6 per constrained field |
| EP | 1 per partition |
| Security (auth endpoint) | 4 auth + 2 per string field |
| Edge Case | 3 |

### Gap Report
Print a detailed gap report:
```
📊 Coverage Gap Analysis — <session_id>
═══════════════════════════════════════════

Gaps found:

  EP_01 POST /auth/sign-up:
    ✅ Positive (4)   ✅ Negative (12)   ⚠️  BVA (0/6) — missing: password boundaries
    ⚠️  Security (2/8) — missing: XSS on firstName, lastName; IDOR test

  EP_03 GET /bookings:
    ⚠️  Edge Case (1/3) — missing: pagination boundary tests
    ⚠️  EP (3/6) — missing: status filter invalid value test

  EP_05 PUT /bookings/{id}/confirm:
    ⚠️  State Transition (0) — missing: all transition tests

  Summary: N endpoints have gaps, N new tests needed
```

If no gaps:
```
✅ Coverage looks complete across all techniques for all endpoints.
   No improvements needed for <session_id>.
```
Stop.

---

## STEP 4 — Confirm Before Generating

Ask:
```
🔧 Found N gaps across M endpoints. Generate improvement tests?

   This will:
   • Add N new test cases to fill the identified gaps
   • Create a NEW session (original session preserved)
   • Re-run distribution and report generation
   • Use parallel batch processing (3 endpoints per batch)

   Proceed? (yes / no):
```

Wait for user reply. If `no` → print "Cancelled." and stop.

---

## STEP 5 — Load Session Config

From the primary session's `session.json`, extract:
- `testing_tool`
- `output_format`
- `qa_team`
- `distribution_strategy`
- `project_name`, `base_url`, `auth_type`

Also read all files from `input/` for full context.

---

## STEP 6 — Generate Improvement Tests (Parallel Batches of 3)

Create a new session ID: `session_YYYYMMDD_HHMMSS_improved`

Run `mkdir -p output/<new_session_id>`

Copy `analysis.json` from the primary session to the new session folder:
Run `cp output/<primary_session_id>/analysis.json output/<new_session_id>/analysis.json`

### Determine the next TC_ID sequence
Scan all existing TC IDs in the primary session. Find the highest NNN per user story.
Continue numbering from there.

### Build gap endpoint list
Collect the list of all endpoints that have at least one gap. These need improvement agents.

### Group gap endpoints into batches of 3

**For EACH BATCH of gap endpoints:**

#### 6a. Announce the batch
Print: `      Batch N/M: launching parallel gap-fill agents for EP_XX, EP_YY, EP_ZZ...`

#### 6b. For each endpoint in the batch, build a gap-fill prompt:

```
Generate ONLY the missing test cases for this endpoint. Return ONLY a raw JSON array.

Endpoint: <same endpoint data from analysis.json>

EXISTING COVERAGE (already tested — DO NOT duplicate these):
<For each technique that already has tests for this endpoint, list the test titles or types:
  Positive: TC_US1_001 "POST /path — Valid all fields", TC_US1_002 ...
  Negative: TC_US1_005 "POST /path — email missing", ...
  (list what already exists so the agent does not regenerate identical tests)
>

GAPS TO FILL (generate ONLY these — this is your complete task):
<List each specific gap, e.g.:
  • BVA for field "password": need min-1 (7), min (8), min+1 (9), max-1 (99), max (100), max+1 (101)
  • Security: XSS test for "firstName" field, XSS test for "lastName" field
  • Security: IDOR test (token for different user → 403)
  • State Transition: CONFIRMED→FINISHED (valid), CANCELLED→CONFIRMED (invalid)
  • Edge Case: pagination page=0→400, page=-1→400, page=99999→200 empty
>

TC_ID prefix: TC_<USX>_ starting at <next_NNN>

Testing tool: <testing_tool>

Return format: raw JSON array, same 14-field structure as always.
Return ONLY the JSON array starting with [ and ending with ].
```

#### 6c. Launch ALL agents in this batch SIMULTANEOUSLY
Send all Agent tool calls for this batch in a single response (parallel tool calls).
Do NOT wait between agents in the same batch.

#### 6d. Collect results
Wait for ALL agents in this batch to return.
- Valid JSON → append to `all_improvement_cases`
- Invalid JSON → retry ONCE; if still invalid, log warning and continue.

#### 6e. Print batch result
Print: `  ✓ Batch N/M: +N new test cases (improvement running total: N)`

---

## STEP 7 — Merge and Write

Combine:
- All test cases from primary session's `test_cases.json`
- All new improvement test cases from `all_improvement_cases`

Write `output/<new_session_id>/test_cases.json` with the merged set.
Update `total_count` and `technique_counts` to reflect the full merged set.

Write `output/<new_session_id>/session.json`:
```json
{
  "session_id": "<new_session_id>",
  "improved_from": "<primary_session_id>",
  "started_at": "<ISO timestamp>",
  "status": "running",
  "project_name": "...",
  "testing_tool": "...",
  "output_format": "...",
  "qa_team": [...],
  "distribution_strategy": "..."
}
```

Print:
```
📈 Improvement summary:
   Original test count : N
   New tests added     : N
   Total test cases    : N
```

---

## STEP 8 — Distribute (Delegated to api-distributor)

Print: `Distributing improved test suite...`

Spawn the `api-distributor` agent with this prompt:

```
Distribute these test cases across the QA team and return the complete distributed_tests.json.

Session ID: <new_session_id>
Project: <project_name>
Base URL: <base_url>
Auth type: <auth_type>
Testing tool: <testing_tool>
Distribution strategy: <distribution_strategy>
QA team: <JSON array of member names>
User stories: <JSON array of US_N strings>
Generated at: <ISO timestamp>

Test cases (JSON array):
<merged test_cases array>

Return ONLY the raw JSON object starting with { and ending with }.
```

Write `output/<new_session_id>/distributed_tests.json` with the returned content.

### Report
If `output_format = "excel"`:
Spawn `api-excel-reporter`:
```
Session ID: <new_session_id>
Input JSON: output/<new_session_id>/distributed_tests.json
Output XLSX: output/<new_session_id>/API_Test_Cases_<new_session_id>.xlsx
Run: python scripts/generate_excel.py "output/<new_session_id>/distributed_tests.json" "output/<new_session_id>/API_Test_Cases_<new_session_id>.xlsx"
```

If `output_format = "word"`:
Spawn `api-word-reporter` similarly.

---

## STEP 9 — Final Summary

Update `output/<new_session_id>/session.json` → `"status": "completed"`.

Print:
```
╔══════════════════════════════════════════════════════════════════╗
║               IMPROVEMENT PIPELINE COMPLETE                      ║
╠══════════════════════════════════════════════════════════════════╣
║  Improved from : <primary_session_id>                           ║
║  New session   : <new_session_id>                               ║
║  File : output/<new_session_id>/API_Test_Cases_<...>.xlsx       ║
╠══════════════════════════════════════════════════════════════════╣
║  Tests added   :  +N  (was N → now N total)                     ║
╠══════════════════════════════════════════════════════════════════╣
║  Gaps closed:                                                    ║
║    • BVA on <N> fields                                          ║
║    • Security: <N> new auth/injection tests                     ║
║    • State Transition: <N> new tests                            ║
║    • <technique>: N tests                                       ║
╠══════════════════════════════════════════════════════════════════╣
║  Team distribution:                                             ║
║    <QA1>  : N tests                                             ║
║    <QA2>  : N tests                                             ║
╚══════════════════════════════════════════════════════════════════╝

Original session preserved at: output/<primary_session_id>/
```

Then ask:
```
🗂️  Keep or clear the new improved session files?

   keep  — keep output/<new_session_id>/ for reference
   clear — delete just this session's folder

   Enter keep or clear (default = keep):
```

- `clear` → run `python scripts/cleanup_output.py --session output/<new_session_id>`
- anything else → print "✅ Files kept at output/<new_session_id>/"

---

## RULES

1. NEVER modify the original session's files — improvements always go in a NEW session folder.
2. YOU write all files directly — never rely on a sub-agent to write.
3. **Parallel batches of 3** — launch all gap-fill agents within a batch SIMULTANEOUSLY in a single response.
4. **api-distributor handles assignment** — spawn it once for Step 8; never do distribution math yourself.
5. Never duplicate test cases that already exist — the gap prompt lists existing coverage.
6. TC IDs must continue the sequence from the last ID in the original session.
7. If any agent returns invalid JSON, retry once with: "Your response was not valid JSON. Return only a raw JSON array."
