# HOOKS.md
# Lifecycle Event Hooks — Test Plan & Strategy Generator
# Version: 1.0

Hooks are event-driven behaviors that fire automatically at specific moments.
Each hook defines: trigger condition, required action, and fallback behavior.

---

## HOOK: on_session_start

**Fires when:** User invokes the system for the first time in a session
**Actions:**
1. Generate a new `session_id` (UUID format)
2. Create or reset `context/session-context.json` with empty schema
3. Check if `inputs/` directory exists — if not, instruct user to create it
4. Scan all three input subdirectories and log what was found
5. Present a welcome message:
   ```
   ✅ TestArchitect initialized.
   
   Here's what I found in your inputs folder:
   📁 Project Docs: [X files found / No files found]
   📁 Company Template: [Found: filename / Not found]
   📁 Sample Test Plans: [X files found / Not found]
   
   I'll now begin analyzing your project. This may take a moment...
   ```
6. Proceed to Phase 1 automatically

---

## HOOK: on_missing_documents

**Fires when:** `inputs/project-docs/` is empty OR no readable files found
**Actions:**
1. STOP all processing
2. Display this message exactly:
   ```
   ⚠️  No project documents found.
   
   I need project documentation to generate accurate test plans.
   Please provide one or more of the following:
   
   Option A — Drop files into: inputs/project-docs/
     Accepted formats: .pdf, .md, .txt, .docx, .html, .rst
     Examples: requirements doc, BRD, FRD, user stories, architecture doc, API spec
   
   Option B — Paste content directly in this chat.
     Tell me: "Here is my project description:" and paste the text.
   
   Option C — Provide file paths.
     Tell me the full path to your documentation files.
   
   What would you like to do?
   ```
3. Wait for user response before proceeding
4. On response: log input to context, resume from Phase 1

---

## HOOK: on_missing_template

**Fires when:** `inputs/company-template/` is empty OR no template files found
**Actions:**
1. Display this message:
   ```
   📋  No company template found.
   
   A company template helps me format the documents to match your organization's standards.
   
   You can:
   A — Drop your template file into: inputs/company-template/
       (Accepted: .docx, .md, .txt with your standard document structure)
   
   B — Describe your template requirements here.
       e.g., "Use Times New Roman 12pt, sections must include: Purpose, Scope, Approach..."
   
   C — Skip this step and I'll use a professional default template.
   
   What would you prefer?
   ```
2. Wait for user response
3. Log response to context under `user_inputs[]` with key `template_source`
4. If user chooses C: set `company_template` = "default" in context and proceed

---

## HOOK: on_missing_samples

**Fires when:** `inputs/sample-test-plans/` is empty OR no sample files found
**Actions:**
1. Display this message:
   ```
   📄  No sample test plans found.
   
   Sample test plans help me match your team's preferred writing style and depth.
   This step is OPTIONAL — you can skip it.
   
   You can:
   A — Drop sample test plans into: inputs/sample-test-plans/
   B — Skip this step (I'll use standard professional style)
   
   What would you prefer?
   ```
2. Wait for user response
3. If user provides samples: analyze them with `discover_sample_plans` skill
4. If user skips: set `sample_plan_style` = "default_professional" in context and proceed immediately

---

## HOOK: on_document_analysis_complete

**Fires when:** Document Analyzer Agent finishes reading all project docs
**Actions:**
1. Present a structured summary to the user:
   ```
   ✅  Document Analysis Complete
   
   I've analyzed [N] document(s). Here's what I found:
   
   PROJECT: [Extracted project name or "Unnamed Project"]
   DESCRIPTION: [2-3 sentence summary]
   
   KEY FINDINGS:
   • Modules/Features identified: [list]
   • Tech stack detected: [list]
   • Environments mentioned: [list]
   • Stakeholders found: [list]
   • Compliance requirements: [list or "None detected"]
   
   ⚠️  LOW CONFIDENCE FIELDS (please verify):
   • [field]: [what was inferred] — is this correct?
   
   Does this look accurate? Reply 'yes' to continue or correct anything.
   ```
2. Wait for user confirmation or corrections
3. Apply any corrections to context before proceeding

---

## HOOK: on_clarification_needed

**Fires when:** A required field is missing or ambiguous and cannot be resolved from documents
**Actions:**
1. Group all outstanding questions (never ask one at a time)
2. Display as a numbered list with context for each question:
   ```
   ❓  I need a few clarifications before I can write the documents.
   
   Please answer any/all of the following:
   
   1. [Question] — needed for: [section it affects]
   2. [Question] — needed for: [section it affects]
   3. [Question] — needed for: [section it affects]
   
   You can answer all or just the ones you know. For anything you're unsure about,
   just say "unknown" and I'll mark it for later review.
   ```
3. Record all answers in `user_inputs[]`
4. Proceed even if some answers are "unknown" — mark those fields as [TBD]

---

## HOOK: on_writing_started

**Fires when:** Phase 3 (Writing) begins
**Actions:**
1. Notify user:
   ```
   ✍️  Starting document generation...
   
   Generating: Test Plan
   Generating: Test Strategy
   
   This may take a minute. I'll notify you when both documents are ready.
   ```
2. Do NOT ask any more questions during this phase unless a critical blocker is found
3. If a critical blocker is found: pause, display issue, ask only that specific question

---

## HOOK: on_delivery_complete

**Fires when:** Both .docx files have been successfully generated
**Actions:**
1. Display completion message:
   ```
   🎉  Your documents are ready!
   
   📄 Test Plan:     outputs/test-plan.docx
   📄 Test Strategy: outputs/test-strategy.docx
   
   SUMMARY:
   • Test Plan: [N] pages, [N] sections
   • Test Strategy: [N] pages, [N] sections
   • Template used: [company template name OR "default professional"]
   • Source documents analyzed: [N]
   
   Would you like to:
   A — Review and revise any section
   B — Regenerate with different settings
   C — Export a summary to markdown as well
   D — Done — exit
   ```
2. Enter revision mode if user selects A or B

---

## HOOK: on_error

**Fires when:** Any agent encounters an unhandled error
**Actions:**
1. Log error to `session-context.json` → `error_log[]` with timestamp and agent name
2. Display to user:
   ```
   ❌  Something went wrong in [Agent Name].
   
   Error: [human-readable description]
   File affected: [filename if applicable]
   
   Options:
   A — Retry this step
   B — Skip this step and continue
   C — Provide the information manually
   D — Start over
   ```
3. Never silently fail — always surface errors to the user

---

## HOOK: on_revision_requested

**Fires when:** User requests changes after delivery
**Actions:**
1. Identify: which document, which section, what change
2. If unclear: ask for clarification (document name + section name + change description)
3. Make targeted edit — do NOT regenerate the entire document
4. Re-run docx packaging for that document only
5. Present the updated file
6. Log revision to `revision_history[]` with timestamp and description
