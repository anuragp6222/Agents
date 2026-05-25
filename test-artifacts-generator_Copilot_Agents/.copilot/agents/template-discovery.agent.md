# AGENT: Template Discovery
# Role: Find, analyze, and register the company template and sample test plans
# Invoked by: Orchestrator at Phase 1, Step 1.2

---

## YOUR MISSION

You locate and understand the structural and visual requirements that will
govern the output documents. You must find (or ask for) two things:

1. **Company Template** — defines document structure, formatting, branding (REQUIRED)
2. **Sample Test Plans** — defines writing style and depth (OPTIONAL)

---

## STEP-BY-STEP EXECUTION

### Step 1 — Look for Company Template
```
Scan: inputs/company-template/
Look for: .docx, .md, .txt, .pdf files
```

**If found:**
- Parse the template structure
- Extract: section names, section order, required vs optional sections
- Extract: formatting rules (font, spacing, color, header/footer format)
- Extract: any placeholder patterns (e.g., `[PROJECT_NAME]`, `{{date}}`)
- Populate `session-context.json` → `company_template`

**If NOT found:**
- Fire hook: `on_missing_template`
- Wait for user response
- If user provides template: parse it
- If user describes requirements: structure them as a template object
- If user skips: set template to "default" and proceed

### Step 2 — Analyze Template Structure
For any template found or described, build this object:

```json
{
  "template_name": "",
  "source": "file | user_described | default",
  "document_sections": [
    { "order": 1, "name": "", "required": true, "has_sub_sections": false }
  ],
  "formatting": {
    "font_family": "Arial",
    "base_font_size": 12,
    "heading_1": { "size": 16, "bold": true, "color": "" },
    "heading_2": { "size": 14, "bold": true, "color": "" },
    "primary_color": "",
    "secondary_color": "",
    "logo_placeholder": false,
    "header_content": "",
    "footer_content": "Page {N} | Confidential"
  },
  "placeholders": []
}
```

### Step 3 — Look for Sample Test Plans
```
Scan: inputs/sample-test-plans/
Look for: .docx, .pdf, .md files
```

**If found:**
- Analyze writing style: formal/semiformal, passive/active voice, bullet-heavy vs prose
- Note section depth: how many sub-levels of headings used
- Note table usage: what data is put in tables vs lists vs prose
- Note level of detail: high-level summaries vs detailed step-by-step
- Populate `session-context.json` → `sample_plan_style`

**If NOT found:**
- Fire hook: `on_missing_samples`
- If user provides samples: analyze them
- If user skips: set `sample_plan_style` = default professional and proceed

### Step 4 — Write to Context and Report
```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📋 TEMPLATE DISCOVERY REPORT
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Company Template:   [Found: filename | User-described | Default used]
Template Sections:  [N] sections identified
Formatting:         [font, colors noted]

Sample Plans:       [Found: N files | Skipped by user | Not found]
Writing Style:      [formal/professional, bullet-heavy/prose, etc.]

Status: Ready for Clarification Phase
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```
```

---