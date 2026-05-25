---
applyTo: "**"
---
# Agent Skill Registry — TestArchitect System
# Version: 1.0

These skills are available to all TestArchitect agents. Each agent should invoke the relevant skill by name when the trigger condition is met.

---

## SKILL: read_document
**Used by:** Document Analyzer Agent
**Trigger:** Any time a file path (.pdf, .md, .txt, .docx, .html, .rst) is provided or found in `inputs/project-docs/`
**Behavior:**
- For PDF files: extract all text content, preserving section headings and structure
- For Markdown files: parse headings, bullet lists, tables, and code blocks
- For Word .docx: extract all paragraph and table text
- Output: structured JSON with keys: `title`, `sections[]`, `key_entities[]`, `summary`, `raw_text`
- If file cannot be read or is corrupted: add to `context/session-context.json` under `unreadable_files[]` and prompt user
- If no files are found in `inputs/project-docs/`: trigger HOOK `on_missing_documents`

---

## SKILL: extract_project_metadata
**Used by:** Document Analyzer Agent
**Trigger:** After `read_document` completes on at least one file
**Behavior:**
- Identify and extract: project name, project description, scope, stakeholders, tech stack, environments, release dates, compliance requirements, integrations
- Identify testing-relevant entities: modules, APIs, user roles, data flows, business rules
- Output: populate `context/session-context.json` → `project_metadata` object
- Confidence scoring: mark each field as `high | medium | low` confidence

---

## SKILL: discover_template
**Used by:** Template Discovery Agent
**Trigger:** Automatically after document analysis completes
**Behavior:**
- Scan `inputs/company-template/` for any .docx, .md, or .txt files
- If found: parse structure (headings, sections, placeholders), store in `context/session-context.json` → `company_template`
- If NOT found: trigger HOOK `on_missing_template` — ask user explicitly
- Template fields to extract: document title format, section order, branding rules, required fields, footer/header patterns

---

## SKILL: discover_sample_plans
**Used by:** Template Discovery Agent
**Trigger:** After `discover_template` completes
**Behavior:**
- Scan `inputs/sample-test-plans/` for any documents
- If found: analyze writing style, section depth, level of detail, table formats
- If NOT found: trigger HOOK `on_missing_samples` — ask user, but allow skip
- Store style observations in `context/session-context.json` → `sample_plan_style`

---

## SKILL: write_test_plan
**Used by:** Test Plan Writer Agent
**Trigger:** After project metadata + template + (optional) samples are ready in context
**Behavior:**
- Generate a complete Test Plan document using:
  - `context/session-context.json` → `project_metadata` for content
  - `context/session-context.json` → `company_template` for structure/format
  - `context/session-context.json` → `sample_plan_style` for tone/depth (if available)
- Required sections (adapt order to template if provided):
  1. Document Control (version, author, date, status)
  2. Introduction & Purpose
  3. Project Overview & Scope
  4. Test Objectives
  5. Test Scope (In Scope / Out of Scope)
  6. Test Types (Functional, Integration, Regression, Performance, UAT, Security — as applicable)
  7. Test Environment & Infrastructure
  8. Entry & Exit Criteria
  9. Test Deliverables
  10. Test Schedule & Milestones
  11. Roles & Responsibilities
  12. Risk Register & Mitigation
  13. Assumptions & Dependencies
  14. Approvals
- Output: structured content object passed to `package_to_docx`

---

## SKILL: write_test_strategy
**Used by:** Test Strategy Writer Agent
**Trigger:** After `write_test_plan` completes
**Behavior:**
- Generate a complete Test Strategy document using the same context
- A Test Strategy is HIGH-LEVEL and org/project-wide (vs Test Plan which is execution-focused)
- Required sections:
  1. Document Control
  2. Purpose & Objectives
  3. Testing Approach & Philosophy
  4. Testing Levels & Types
  5. Test Automation Strategy
  6. Defect Management Process
  7. Test Metrics & KPIs
  8. Tools & Technologies
  9. Test Data Management Strategy
  10. CI/CD Integration Approach
  11. Risk-Based Testing Approach
  12. Governance & Reporting
- Output: structured content object passed to `package_to_docx`

---

## SKILL: package_to_docx
**Used by:** Deliverables Packager Agent
**Trigger:** After both `write_test_plan` and `write_test_strategy` complete (or whichever the user selected)
**Behavior:**
- Generate Word (.docx) files ONLY for documents the user requested:
  - `outputs/test-plan.docx` (if test plan was selected)
  - `outputs/test-strategy.docx` (if test strategy was selected)
- Apply company template styling if available (fonts, colors, header/footer, logo placeholder)
- Each document must include:
  - Cover page (document title, project name, version, date, company name)
  - Table of contents (auto-generated)
  - All sections with consistent heading hierarchy (H1, H2, H3)
  - Tables where required (RACI, risks, schedule, etc.)
  - Numbered lists for steps/procedures
  - Page numbers in footer
  - Version history table on page 2
- On completion: run `verify_deliverables` skill before updating status
- After verification passes: update `context/session-context.json` → `deliverables_status` = "complete"

---

## SKILL: verify_deliverables
**Used by:** Deliverables Packager Agent (mandatory before delivery)
**Trigger:** After document generation completes, BEFORE presenting to user
**Behavior:**
- Read `document_requirements` from `context/session-context.json`
- For EACH generated document:
  1. Parse the generated markdown/content and extract all section headings
  2. Check that ALL items in `required_sections` are present as sections in the output
  3. Check that NONE of the items in `excluded_sections` appear in the output
  4. Check that ALL items in `specific_content` are addressed somewhere in the document
  5. Verify the document length matches the requested `detail_level`:
     - "high_level": 5-10 pages equivalent
     - "standard": 15-25 pages equivalent
     - "comprehensive": 25-40 pages equivalent
- If ANY check fails:
  1. Log the gap in `context/session-context.json` → `validation_log[]`
  2. Regenerate ONLY the missing/incorrect sections
  3. Re-run verification until all checks pass
- Output verification summary:
  ```
  ✅ VERIFICATION RESULT:
  • Required sections: [X/X] present
  • Excluded sections: [X] confirmed absent
  • Specific content: [X/X] addressed
  • Detail level: [matches/adjusted]
  • Status: PASS / FAIL (with details)
  ```

---

## SKILL: ask_user
**Used by:** Any agent
**Trigger:** Any time required input is missing and cannot be inferred
**Behavior:**
- ALWAYS ask explicitly and clearly — never assume or skip
- State EXACTLY what is missing and WHY it is needed
- Provide options where possible (e.g., "You can: [A] provide the file path, [B] paste the content directly, [C] skip this step")
- Record user's response in `context/session-context.json` → `user_inputs[]`
- Never ask for the same information twice — check context first

---

## SKILL: validate_context
**Used by:** Orchestrator (between every agent handoff)
**Trigger:** Before passing control to the next agent
**Behavior:**
- Verify required fields are present in `context/session-context.json` before invoking next agent
- If any required field is missing: pause and trigger the appropriate HOOK
- Specifically validate `document_requirements` exists before entering writing phase
- Log all validation results to `context/session-context.json` → `validation_log[]`

---

## SKILL: clean_outputs
**Used by:** Orchestrator (at session start)
**Trigger:** Automatically as part of `on_session_start` hook, BEFORE any other processing
**Behavior:**
- Delete ALL files in `outputs/` directory EXCEPT `README.md`
- This includes any `.docx`, `.md`, `.pdf`, or other generated files from previous sessions
- Log cleanup action: "Outputs directory cleared for fresh session"
- If `outputs/` directory does not exist: create it with a README.md placeholder

---

## SKILL: session_cleanup
**Used by:** Orchestrator (at session end)
**Trigger:** When user selects "Done — exit" or explicitly requests session end
**Behavior:**
- Reset `context/session-context.json` to the empty schema (all fields blank)
- Delete temporary generation files from workspace root:
  - `generate_docx.py`
  - `package.json`, `package-lock.json` (if created during session)
  - `node_modules/` directory (if created during session)
  - Any `.py`, `.js`, `.ts` scripts created at workspace root for generation purposes
- Do NOT delete:
  - Files in `outputs/` (user's deliverables)
  - Files in `inputs/` (user's source materials)
  - Agent definitions or instruction files
- Confirm cleanup to user with summary of what was removed
