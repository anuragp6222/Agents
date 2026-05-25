---
applyTo: "**"
---
# Agent Skill Registry — TestCaseArchitect System
# Version: 1.0

These skills are available to all TestCaseArchitect agents. Each agent should invoke the relevant skill by name when the trigger condition is met.

---

## SKILL: parse_user_story
**Used by:** User Story Analyzer Agent
**Trigger:** When a user story (text, file, or pasted content) is provided
**Behavior:**
- Parse the user story into structured components:
  - Role (As a...)
  - Goal (I want to...)
  - Benefit (So that...)
  - Acceptance Criteria (list)
  - Business Rules (list)
  - Non-functional requirements
- For each Acceptance Criterion, extract:
  - Testable condition
  - Input data involved
  - Expected output/behavior
  - Error scenarios implied
- Output: Structured JSON stored in `context/session-context.json` → `user_story`

---

## SKILL: identify_testable_elements
**Used by:** User Story Analyzer Agent
**Trigger:** After `parse_user_story` completes
**Behavior:**
- From the parsed user story, identify ALL testable elements:
  ```json
  {
    "input_fields": [
      {
        "name": "field_name",
        "type": "text | number | email | date | select | checkbox | file",
        "constraints": {
          "required": true/false,
          "min_length": null,
          "max_length": null,
          "min_value": null,
          "max_value": null,
          "pattern": null,
          "allowed_values": [],
          "format": ""
        }
      }
    ],
    "api_endpoints": [
      {
        "method": "GET | POST | PUT | DELETE | PATCH",
        "path": "/api/...",
        "request_body": {},
        "query_params": [],
        "headers": [],
        "auth_required": true/false,
        "response_codes": [200, 400, 401, 403, 404, 500]
      }
    ],
    "business_rules": [
      {
        "rule_id": "BR_001",
        "description": "",
        "conditions": [],
        "actions": [],
        "priority": "high | medium | low"
      }
    ],
    "workflows": [
      {
        "name": "",
        "states": [],
        "transitions": [{"from": "", "to": "", "trigger": "", "guard": ""}],
        "initial_state": "",
        "final_states": []
      }
    ],
    "validations": [
      {
        "field": "",
        "rule": "",
        "error_message": ""
      }
    ],
    "integrations": [
      {
        "system": "",
        "type": "API | Database | Message Queue | File System",
        "direction": "inbound | outbound | bidirectional"
      }
    ]
  }
  ```
- Store in context for technique selection

---

## SKILL: apply_boundary_value_analysis
**Used by:** Technique Selector Agent, UI Test Writer Agent, API Test Writer Agent
**Trigger:** When a field/parameter has numeric or length constraints
**Behavior:**
- For each constrained field, generate a BVA table:
  ```
  Field: [field_name]
  Type: [data type]
  Range: [min] to [max]
  
  Test Values:
  | # | Value | Category | Expected Result |
  |---|-------|----------|-----------------|
  | 1 | min - 1 | Below minimum (invalid) | Reject with error |
  | 2 | min | Minimum boundary (valid) | Accept |
  | 3 | min + 1 | Just above minimum (valid) | Accept |
  | 4 | nominal | Typical value (valid) | Accept |
  | 5 | max - 1 | Just below maximum (valid) | Accept |
  | 6 | max | Maximum boundary (valid) | Accept |
  | 7 | max + 1 | Above maximum (invalid) | Reject with error |
  ```
- For string length: 0, 1, min, mid, max-1, max, max+1
- For dates: start_date-1, start_date, end_date, end_date+1
- For collections: 0, 1, typical, max-1, max, max+1
- Store tables in `context/session-context.json` → `test_design.bva_tables`

---

## SKILL: apply_equivalence_partitioning
**Used by:** Technique Selector Agent, UI Test Writer Agent, API Test Writer Agent
**Trigger:** When a field/parameter can be divided into valid/invalid classes
**Behavior:**
- For each field, identify equivalence classes:
  ```
  Field: [field_name]
  
  Valid Classes:
  | Class ID | Description | Representative Value | Expected |
  |----------|-------------|---------------------|----------|
  | VC_1 | Valid lowercase email | user@domain.com | Accept |
  | VC_2 | Valid with subdomain | user@sub.domain.com | Accept |
  
  Invalid Classes:
  | Class ID | Description | Representative Value | Expected |
  |----------|-------------|---------------------|----------|
  | IC_1 | Missing @ symbol | userdomain.com | Reject |
  | IC_2 | Empty string | "" | Reject |
  | IC_3 | Special chars only | @#$%^& | Reject |
  | IC_4 | SQL injection | '; DROP TABLE | Reject |
  | IC_5 | Null value | null | Reject |
  ```
- One test from each class is sufficient (partition representative)
- Store in `context/session-context.json` → `test_design.equivalence_classes`

---

## SKILL: apply_decision_table
**Used by:** Technique Selector Agent
**Trigger:** When multiple conditions combine to produce different outcomes
**Behavior:**
- Build a decision table for complex business rules:
  ```
  Rule: [Business rule description]
  
  | Condition/Action | Rule 1 | Rule 2 | Rule 3 | Rule 4 |
  |------------------|--------|--------|--------|--------|
  | Condition 1      | T      | T      | F      | F      |
  | Condition 2      | T      | F      | T      | F      |
  | Action 1         | X      |        | X      |        |
  | Action 2         |        | X      |        | X      |
  ```
- Each column becomes a test case
- Store in `context/session-context.json` → `test_design.decision_tables`

---

## SKILL: apply_state_transition
**Used by:** Technique Selector Agent
**Trigger:** When a feature involves status/state changes or workflows
**Behavior:**
- Model the state machine:
  ```
  States: [S1, S2, S3, ...]
  Events: [E1, E2, E3, ...]
  
  State Transition Table:
  | Current State | Event | Next State | Action | Guard |
  |---------------|-------|------------|--------|-------|
  | Draft | Submit | Pending | Send notification | All fields valid |
  | Pending | Approve | Active | Activate user | Admin role |
  | Pending | Reject | Draft | Send rejection | Reason provided |
  
  Invalid Transitions (must test these!):
  | Current State | Event | Expected | Reason |
  |---------------|-------|----------|--------|
  | Active | Submit | Error | Already active |
  | Draft | Approve | Error | Not submitted |
  ```
- Generate tests for: all valid transitions, all invalid transitions, all states reachable
- Store in `context/session-context.json` → `test_design.state_transitions`

---

## SKILL: apply_error_guessing
**Used by:** All Writer Agents
**Trigger:** Always — applied as a final pass on all test cases
**Behavior:**
- Apply senior QA intuition to guess likely errors:
  ```
  Category: Common Input Errors
  - Empty/null submissions
  - Maximum length + 1 character
  - Special characters: !@#$%^&*()_+-=[]{}|;':\",./<>?
  - Unicode characters: 中文, العربية, emoji 🎉
  - Leading/trailing whitespace
  - Only whitespace
  - HTML tags: <script>alert('xss')</script>
  - SQL injection: ' OR 1=1 --
  - Very long strings (10000+ characters)
  
  Category: Session/Auth Errors
  - Expired token
  - Invalid token format
  - Missing authorization header
  - Wrong role/permission level
  - Concurrent sessions
  
  Category: Network/System Errors
  - Request timeout
  - Server 500 error handling
  - Duplicate submission (double-click)
  - Browser back button after submission
  - Refresh during processing
  - Loss of internet connectivity mid-operation
  
  Category: Data Integrity
  - Concurrent modification by two users
  - Referencing deleted records
  - Circular references
  - Maximum pagination edge cases
  ```
- Store in `context/session-context.json` → `test_design.error_guesses`

---

## SKILL: generate_ui_test_cases
**Used by:** UI Test Case Writer Agent
**Trigger:** When test_scope.type is "ui" or "both"
**Behavior:**
- Generate test cases for ALL identified UI elements and interactions
- Cover each field with: valid input, invalid input, boundary values, empty, special chars
- Cover each form with: complete submission, partial submission, reset, validation messages
- Cover navigation: links, buttons, redirects, back button behavior
- Cover display: data loading, empty states, error states, pagination
- Cover responsiveness: window resize, mobile viewport (if in scope)
- Cover accessibility: tab navigation, screen reader labels, color contrast (if in scope)
- Format each TC per the format in copilot-instructions.md
- Write output to `outputs/ui-test-cases.md`

---

## SKILL: generate_api_test_cases
**Used by:** API Test Case Writer Agent
**Trigger:** When test_scope.type is "api" or "both"
**Behavior:**
- Generate test cases for ALL identified API endpoints
- Cover for each endpoint:
  - Happy path (valid request → expected response)
  - Invalid request body (missing fields, wrong types, extra fields)
  - Invalid/missing authentication
  - Authorization (wrong role)
  - Invalid URL parameters
  - Boundary values in request parameters
  - Response status codes (200, 201, 400, 401, 403, 404, 409, 422, 500)
  - Response body structure validation
  - Response headers validation
  - Pagination edge cases (page 0, negative, beyond max)
  - Rate limiting behavior
  - Concurrent requests / idempotency
  - Large payload handling
  - Content-type validation
- Format each TC per the format in copilot-instructions.md
- Write output to `outputs/api-test-cases.md`

---

## SKILL: classify_test_cases
**Used by:** Classification Agent
**Trigger:** After all test cases are generated
**Behavior:**
- For EVERY test case, assign:
  1. **Priority**: Based on business impact and frequency of use
     - P0: System cannot function without this working
     - P1: Major feature impacted, workaround may exist
     - P2: Minor feature, edge case, cosmetic
     - P3: Nice-to-have, very edge case
  2. **Test Type**: Functional, Non-Functional, Security, Performance, Usability, Accessibility
  3. **Technique**: Which technique generated it (BVA, EP, Decision Table, State Transition, Error Guessing, Exploratory)
  4. **Category**:
     - Smoke: Must pass for build to be acceptable (P0 happy paths)
     - Sanity: Quick check on specific area after change
     - Regression: Full suite to ensure no regressions
     - Critical Path: Business-critical end-to-end flows
     - Extended: Edge cases, BVA extremes, uncommon paths
  5. **Approach**:
     - Black Box: Testing without knowledge of internals (input → output)
     - White Box: Testing with knowledge of code structure (branch coverage)
     - Grey Box: Combination (knowing DB schema, knowing API contracts)
- Update all TCs with their classifications
- Generate statistics summary

---

## SKILL: generate_traceability_matrix
**Used by:** Deliverables Packager Agent
**Trigger:** After classification is complete
**Behavior:**
- Create a Requirement Traceability Matrix (RTM):
  ```
  | AC ID | Acceptance Criterion | Test Case IDs | Coverage |
  |-------|---------------------|---------------|----------|
  | AC_1 | User can register | TC_001, TC_002, ... | 100% |
  | AC_2 | Password validation | TC_010, TC_011, ... | 100% |
  ```
- Identify any gaps (ACs without test cases)
- Calculate coverage percentage
- Store in outputs/test-case-summary.md

---

## SKILL: verify_completeness
**Used by:** Deliverables Packager Agent (mandatory before delivery)
**Trigger:** After generation completes, BEFORE presenting to user
**Behavior:**
- Check that:
  1. Every acceptance criterion has ≥ 3 test cases
  2. All applicable techniques have been applied
  3. Every test case has all classification tags
  4. Boundary values cover min, max, and out-of-range
  5. Equivalence classes cover valid and invalid partitions
  6. Error guessing covers security scenarios
  7. At least some test cases per category (smoke, regression, etc.)
- If gaps found: regenerate missing test cases before delivery
- Output verification report

---

## SKILL: export_test_cases
**Used by:** Deliverables Packager Agent
**Trigger:** On user request for specific format
**Behavior:**
- Support export formats:
  - **Markdown** (default): Structured .md files with tables
  - **JSON**: Machine-readable format for test management tools
  - **CSV**: For spreadsheet import
  - **Excel**: Formatted .xlsx with sheets per category
- Each format includes all classifications and metadata

---

## SKILL: clean_outputs
**Used by:** Orchestrator (at session start)
**Trigger:** Automatically as part of `on_session_start` hook
**Behavior:**
- Delete ALL files in `outputs/` directory EXCEPT `README.md`
- Log cleanup action

---

## SKILL: session_cleanup
**Used by:** Orchestrator (at session end)
**Trigger:** When user explicitly requests session end
**Behavior:**
- Reset `context/session-context.json` to empty schema
- Delete temporary files
- Keep `outputs/` intact
- Confirm cleanup to user

---

## SKILL: ask_user
**Used by:** Any agent
**Trigger:** When required input is missing or ambiguous
**Behavior:**
- State EXACTLY what is missing and WHY
- Provide options where possible
- Record response in `context/session-context.json` → `user_inputs[]`
- Never ask for the same information twice

---

## SKILL: validate_context
**Used by:** Orchestrator (between agent handoffs)
**Trigger:** Before passing control to next agent
**Behavior:**
- Verify required fields for next agent are populated
- If missing: pause and trigger appropriate HOOK
- Log validation results
