# SKILLS.md
# Agent Skill Registry — Test Plan & Strategy Generator System
# Version: 1.0
# Usage: Referenced by INSTRUCTIONS.md and all agent prompt files.

---

## SKILL: read_document
**Used by:** Document Analyzer Agent
**Trigger:** Any time a file path (.pdf, .md, .txt, .docx, .html, .rst) is provided or found in `inputs/project-docs/`
**Behavior:**
- For PDF files: extract all text content, preserving section headings and structure
- For Markdown files: parse headings, bullet lists, tables, and code blocks
- For Word .docx: extract all paragraph and table text
- Output: structured JSON with keys: `title`, `sections[]`, `key_entities[]`, `summary`, `raw_text`
- If file cannot be read or is corrupted: add to `session-context.json` under `unreadable_files[]` and prompt user
- If no files are found in `inputs/project-docs/`: trigger HOOK `on_missing_documents`

---

## SKILL: extract_project_metadata
**Used by:** Document Analyzer Agent
**Trigger:** After read_document completes on at least one file
**Behavior:**
- Identify and extract: project name, project description, scope, stakeholders, tech stack, environments, release dates, compliance requirements, integrations
- Identify testing-relevant entities: modules, APIs, user roles, data flows, business rules
- Output: populate `session-context.json` → `project_metadata` object
- Confidence scoring: mark each field as `high | medium | low` confidence

---

## SKILL: discover_template
**Used by:** Template Discovery Agent
**Trigger:** Automatically after document analysis completes
**Behavior:**
- Scan `inputs/company-template/` for any .docx, .md, or .txt files
- If found: parse structure (headings, sections, placeholders), store in `session-context.json` → `company_template`
- If NOT found: trigger HOOK `on_missing_template` — ask user explicitly
- Template fields to extract: document title format, section order, branding rules, required fields, footer/header patterns

---

## SKILL: discover_sample_plans
**Used by:** Template Discovery Agent
**Trigger:** After discover_template completes
**Behavior:**
- Scan `inputs/sample-test-plans/` for any documents
- If found: analyze writing style, section depth, level of detail, table formats
- If NOT found: trigger HOOK `on_missing_samples` — ask user, but allow skip
- Store style observations in `session-context.json` → `sample_plan_style`

---

## SKILL: write_test_plan
**Used by:** Test Plan Writer Agent
**Trigger:** After project metadata + template + (optional) samples are ready
**Behavior:**
- Generate a complete Test Plan document using:
  - `session-context.json` → `project_metadata` for content
  - `session-context.json` → `company_template` for structure/format
  - `session-context.json` → `sample_plan_style` for tone/depth (if available)
- Required sections (adapt to template if provided):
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
- Output: structured content object ready for docx packaging

---

## SKILL: write_test_strategy
**Used by:** Test Strategy Writer Agent
**Trigger:** After write_test_plan completes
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
- Output: structured content object ready for docx packaging

---

## SKILL: package_to_docx
**Used by:** Deliverables Packager Agent
**Trigger:** After both write_test_plan and write_test_strategy complete
**Behavior:**
- Generate two separate Word (.docx) files:
  - `outputs/test-plan.docx`
  - `outputs/test-strategy.docx`
- Apply company template styling if available (fonts, colors, header/footer, logo placeholder)
- Each document must include:
  - Cover page (document title, project name, version, date, company name)
  - Table of contents (auto-generated)
  - All sections with consistent heading hierarchy (H1, H2, H3)
  - Tables where required (RACI, risks, schedule, etc.)
  - Numbered lists for steps/procedures
  - Page numbers in footer
  - Version history table on page 2
- On completion: update `session-context.json` → `deliverables_status` = "complete"

---

## SKILL: ask_user
**Used by:** Any agent
**Trigger:** Any time required input is missing and cannot be inferred
**Behavior:**
- ALWAYS ask explicitly and clearly — never assume or skip
- State EXACTLY what is missing and WHY it is needed
- Provide options where possible (e.g., "You can: [A] provide the file path, [B] paste the content directly, [C] skip this step")
- Record user's response in `session-context.json` → `user_inputs[]`
- Never ask for the same information twice — check context first

---

## SKILL: validate_context
**Used by:** Orchestrator
**Trigger:** Before each agent handoff
**Behavior:**
- Verify required fields are present in `session-context.json` before passing to next agent
- If any required field is missing: pause and trigger appropriate HOOK
- Log all validation results to `session-context.json` → `validation_log[]`