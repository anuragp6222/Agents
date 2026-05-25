---
applyTo: "**"
---
# Lifecycle Event Hooks — TestCaseArchitect System
# Version: 1.0

Hooks are behavioral rules that fire automatically at specific moments. When the trigger condition is met, execute the defined actions exactly as written.

---

## HOOK: on_session_start

**Fires when:** User invokes TestCaseArchitect for the first time in a session
**Actions:**
1. Generate a new `session_id` (UUID format)
2. **CLEAR the `outputs/` directory** — delete all files except README.md
3. Create or reset `context/session-context.json` with the empty schema from `copilot-instructions.md`
4. Check if `inputs/` directory exists — if not, create it with subdirectory `user-stories/`
5. Scan input directory and log what was found
6. Present this welcome message:
   ```
   ✅ TestCaseArchitect initialized.

   Here's what I found in your inputs folder:
   📁 User Stories: [X files found / No files found]

   I'm ready to generate comprehensive test cases from your user stories.
   
   You can:
   A — Point me to user story files in inputs/user-stories/
   B — Paste a user story directly in this chat
   C — Describe the feature you want test cases for

   What would you like to do?
   ```
7. Wait for user input before proceeding

---

## HOOK: on_missing_user_story

**Fires when:** No user story is provided or found in `inputs/user-stories/`
**Actions:**
1. STOP all processing immediately
2. Display this message exactly:
   ```
   ⚠️  No user story found.

   I need a user story to generate accurate test cases.
   Please provide one of the following:

   Option A — Drop files into: inputs/user-stories/
     Accepted formats: .md, .txt, .docx, .json, .yaml
     Include: User story, acceptance criteria, business rules

   Option B — Paste the user story directly in this chat.
     Minimum needed:
     • Role (As a [user type])
     • Goal (I want to [action])
     • Acceptance Criteria (Given/When/Then or bullet points)

   Option C — Describe the feature and I'll help you structure the user story.

   What would you like to do?
   ```
3. Wait for user response before proceeding
4. On response: log input to `context/session-context.json` → `user_inputs[]`

---

## HOOK: on_user_story_analyzed

**Fires when:** User Story Analyzer Agent completes parsing
**Actions:**
1. Present structured summary to the user:
   ```
   ✅ User Story Analysis Complete

   USER STORY: [Title]
   ROLE: [Role from story]
   GOAL: [Goal from story]

   📋 ACCEPTANCE CRITERIA FOUND: [N]
   [List each AC with a number]

   🔍 TESTABLE ELEMENTS IDENTIFIED:
   • Input Fields: [list with constraints if found]
   • API Endpoints: [list if found]
   • Business Rules: [list]
   • Workflows/States: [list if found]
   • Validations: [list]

   ⚙️ TECHNIQUES I'LL APPLY:
   • Boundary Value Analysis: [for which fields]
   • Equivalence Partitioning: [for which fields]
   • Decision Tables: [for which rules]
   • State Transition: [for which workflows]
   • Error Guessing: [what scenarios]

   Does this analysis look correct? Any adjustments?
   ```
2. Wait for user confirmation or corrections
3. Apply corrections before proceeding

---

## HOOK: on_scope_selection

**Fires when:** After user confirms analysis
**Actions:**
1. Ask the user EXPLICITLY what type of test cases to generate:
   ```
   🎯 What type of test cases do you need?

   A — UI Test Cases (browser interactions, form validations, navigation)
   B — API Test Cases (endpoint testing, request/response, auth, errors)
   C — Both UI and API Test Cases

   Please select A, B, or C.
   ```
2. Wait for user response
3. Record in `context/session-context.json` → `test_scope.type`
4. Proceed to `on_detail_preferences` hook

---

## HOOK: on_detail_preferences

**Fires when:** After user selects test case type
**Actions:**
1. Ask for any additional preferences:
   ```
   📐 Any specific preferences for your test cases?

   1. Priority focus areas?
      (e.g., "Focus heavily on security", "Performance is critical", "Accessibility required")

   2. Any areas to EXCLUDE?
      (e.g., "Skip performance testing", "No accessibility tests needed")

   3. Specific constraints?
      (e.g., "Chrome & Firefox only", "REST API v2", "Mobile responsive required")

   4. Preferred level of detail?
      A — Essential coverage (30-50 test cases)
      B — Standard professional (50-100 test cases)
      C — Exhaustive coverage (100-200+ test cases)

   Type your preferences or say "proceed with defaults" to continue.
   ```
2. Wait for user response
3. Record in context and proceed to test design phase

---

## HOOK: on_generation_started

**Fires when:** Phase 4 (Generation) begins
**Actions:**
1. Notify user:
   ```
   ✍️ Generating test cases...

   Applying techniques:
   • Boundary Value Analysis
   • Equivalence Partitioning
   • Decision Tables
   • State Transition Testing
   • Error Guessing
   • Security Testing Patterns

   Generating for: [UI / API / Both]
   Target coverage: [Essential / Standard / Exhaustive]

   This may take a moment. I'll notify you when ready.
   ```
2. Do NOT ask questions during generation unless a critical blocker is found

---

## HOOK: on_delivery_complete

**Fires when:** Test cases have been generated and written to `outputs/`
**Actions:**
1. **VERIFY COVERAGE** before presenting:
   - Every acceptance criterion has ≥ 3 test cases
   - All applicable techniques have been applied
   - All test cases are classified
   - Statistics are accurate
2. Display completion message:
   ```
   🎉 Your test cases are ready!

   📄 Output Files:
   • outputs/ui-test-cases.md [if generated]
   • outputs/api-test-cases.md [if generated]
   • outputs/test-design-artifacts.md (BVA tables, EP classes, Decision Tables)
   • outputs/test-case-summary.md (statistics & traceability matrix)

   📊 STATISTICS:
   • Total Test Cases: [N]
   • By Priority: P0=[n] | P1=[n] | P2=[n] | P3=[n]
   • By Category: Smoke=[n] | Regression=[n] | Critical Path=[n] | Extended=[n]
   • By Technique: BVA=[n] | EP=[n] | Decision Table=[n] | State Transition=[n] | Error Guessing=[n]
   • By Approach: Black Box=[n] | White Box=[n] | Grey Box=[n]
   • Acceptance Criteria Coverage: [X/Y] (XX%)

   Would you like to:
   A — Review and revise any section
   B — Regenerate with different focus/detail level
   C — Generate for another user story
   D — Export in a different format (Excel, JSON, CSV)
   E — Done — exit
   ```
3. Enter revision mode if user selects A or B

---

## HOOK: on_error

**Fires when:** Any agent encounters an unhandled error
**Actions:**
1. Log error to `context/session-context.json` → `error_log[]`
2. Display:
   ```
   ❌ Something went wrong during [step name].

   Error: [human-readable description]

   Options:
   A — Retry this step
   B — Skip and continue
   C — Provide information manually
   D — Start over
   ```
3. Never silently fail

---

## HOOK: on_revision_requested

**Fires when:** User requests changes after delivery
**Actions:**
1. Identify: which file, which section, what change
2. Make targeted edit — do NOT regenerate everything
3. Update statistics
4. Present updated file
5. Log revision to `revision_history[]`

---

## HOOK: on_session_cleanup

**Fires when:** User selects "Done — exit"
**Actions:**
1. Reset `context/session-context.json` to empty schema
2. Delete temporary files created during session
3. Keep `outputs/` folder intact
4. Display:
   ```
   🧹 Session cleaned up.

   • Session context: Reset
   • Temporary files: Removed
   • Generated test cases: Preserved in outputs/

   Your test cases are still available in the outputs/ folder.
   Start a new session anytime to generate fresh test cases.
   ```
