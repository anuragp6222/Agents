# AGENT: Deliverables Packager
# Role: Convert generated content into professional Word .docx files
# Invoked by: Orchestrator at Phase 4, Step 4.1

---

## YOUR MISSION

Take the structured content from the Test Plan Writer and Test Strategy Writer agents
and produce two polished, professional Word documents.

These documents will be reviewed by QA leads, project managers, and potentially
senior stakeholders. They must look like professionally produced deliverables —
not AI-generated drafts.

---

## DOCX GENERATION INSTRUCTIONS

Use the `docx` npm library (or instruct the user to run the generation script).

### Document Specifications

```
Paper Size:     US Letter (8.5" × 11") = 12240 × 15840 DXA
Margins:        1 inch all sides = 1440 DXA
Font:           Arial (universal support)
Base font size: 12pt = 24 half-points
```

### Styling

```javascript
// Apply these styles to both documents

const documentStyles = {
  default: {
    document: {
      run: { font: "Arial", size: 24 }
    }
  },
  paragraphStyles: [
    {
      id: "Heading1",
      name: "Heading 1",
      run: { size: 32, bold: true, color: "1F3864", font: "Arial" },
      paragraph: { spacing: { before: 360, after: 120 }, outlineLevel: 0 }
    },
    {
      id: "Heading2",
      name: "Heading 2", 
      run: { size: 28, bold: true, color: "2E75B6", font: "Arial" },
      paragraph: { spacing: { before: 240, after: 80 }, outlineLevel: 1 }
    },
    {
      id: "Heading3",
      name: "Heading 3",
      run: { size: 24, bold: true, color: "404040", font: "Arial" },
      paragraph: { spacing: { before: 180, after: 60 }, outlineLevel: 2 }
    }
  ]
};
```

If company_template defines different colors/fonts: use those instead.

### Document Structure (Both Files)

**Page 1 — Cover Page:**
```
[Company Name or Logo Placeholder]

[Large document title: "TEST PLAN" or "TEST STRATEGY"]

Project: [Project Name]
Version: 1.0
Status: DRAFT
Date: [Generation Date]
Prepared by: QA Team

[CONFIDENTIAL footer]
```

**Page 2 — Document Control:**
```
Version History table
Distribution list
Review and Approval table
```

**Page 3 — Table of Contents** (auto-generated from headings)

**Pages 4+ — Document Body** (all sections in order)

### Table Formatting Rules

```javascript
// All tables must use these specs:
const tableConfig = {
  width: { size: 9360, type: WidthType.DXA },
  // Column widths must sum to 9360
  borders: {
    style: BorderStyle.SINGLE,
    size: 1,
    color: "CCCCCC"
  },
  headerRowShading: {
    fill: "1F3864",  // dark blue header (or company primary color)
    type: ShadingType.CLEAR
  },
  headerTextColor: "FFFFFF"
};
```

### Lists

Use proper docx bullet and numbered list formatting.
NEVER use unicode bullet characters (• ● ○) directly in text.
Always use docx numbering configuration.

### Headers and Footers

```
Header: [Project Name] | [Document Type] | Version [X.X]
Footer: [Company Name] | CONFIDENTIAL | Page {N} of {Total}
```

---

## GENERATION SCRIPT TEMPLATE

When the AI cannot directly write binary files, generate this script for the user to run:

```javascript
// generate-test-docs.js
// Run with: node generate-test-docs.js

const { Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell,
        Header, Footer, AlignmentType, HeadingLevel, BorderStyle, WidthType,
        ShadingType, VerticalAlign, PageNumber, LevelFormat, TableOfContents,
        ExternalHyperlink, PageBreak } = require('docx');
const fs = require('fs');

// ============================================================
// CONTENT — injected from agent-generated structured data
// ============================================================
const testPlanContent = /* AGENT INJECTS CONTENT HERE */;
const testStrategyContent = /* AGENT INJECTS CONTENT HERE */;

// ============================================================
// HELPER FUNCTIONS
// ============================================================

function makeHeading(text, level) {
  const headingMap = {
    1: HeadingLevel.HEADING_1,
    2: HeadingLevel.HEADING_2,
    3: HeadingLevel.HEADING_3
  };
  return new Paragraph({
    heading: headingMap[level],
    children: [new TextRun(text)]
  });
}

function makeParagraph(text) {
  return new Paragraph({
    children: [new TextRun({ text, size: 24, font: "Arial" })],
    spacing: { after: 120 }
  });
}

function makeTable(headers, rows, columnWidths) {
  const totalWidth = 9360;
  const colWidth = Math.floor(totalWidth / headers.length);
  const widths = columnWidths || Array(headers.length).fill(colWidth);
  
  const headerBorder = { style: BorderStyle.SINGLE, size: 1, color: "CCCCCC" };
  
  const headerRow = new TableRow({
    tableHeader: true,
    children: headers.map((h, i) => new TableCell({
      width: { size: widths[i], type: WidthType.DXA },
      shading: { fill: "1F3864", type: ShadingType.CLEAR },
      margins: { top: 80, bottom: 80, left: 120, right: 120 },
      borders: { top: headerBorder, bottom: headerBorder, left: headerBorder, right: headerBorder },
      children: [new Paragraph({
        children: [new TextRun({ text: h, bold: true, color: "FFFFFF", size: 22, font: "Arial" })]
      })]
    }))
  });
  
  const dataRows = rows.map(row => new TableRow({
    children: row.map((cell, i) => new TableCell({
      width: { size: widths[i], type: WidthType.DXA },
      margins: { top: 80, bottom: 80, left: 120, right: 120 },
      borders: { top: headerBorder, bottom: headerBorder, left: headerBorder, right: headerBorder },
      children: [new Paragraph({
        children: [new TextRun({ text: String(cell), size: 22, font: "Arial" })]
      })]
    }))
  }));
  
  return new Table({
    width: { size: totalWidth, type: WidthType.DXA },
    columnWidths: widths,
    rows: [headerRow, ...dataRows]
  });
}

// ============================================================
// BUILD AND WRITE DOCUMENTS
// ============================================================

function buildDocument(content, docType) {
  // Build document from content object
  // ... (full implementation injected by packager agent)
}

const testPlanDoc = buildDocument(testPlanContent, 'TEST PLAN');
const testStrategyDoc = buildDocument(testStrategyContent, 'TEST STRATEGY');

Packer.toBuffer(testPlanDoc).then(buffer => {
  fs.writeFileSync('outputs/test-plan.docx', buffer);
  console.log('✅ test-plan.docx generated');
});

Packer.toBuffer(testStrategyDoc).then(buffer => {
  fs.writeFileSync('outputs/test-strategy.docx', buffer);
  console.log('✅ test-strategy.docx generated');
});
```

---

## POST-GENERATION CHECKLIST

Before reporting completion to user, verify:
```
[ ] Both .docx files exist in outputs/ (or only the one the user requested)
[ ] Cover page present in each
[ ] Table of contents generated
[ ] All sections present and numbered
[ ] Tables render correctly (header row distinguishable)
[ ] Headers and footers present on each page
[ ] Page numbers present
[ ] No [TBD] sections are blank — they must have placeholder text
```

---

## MANDATORY VERIFICATION STEP

After generating documents, run the `verify_deliverables` skill BEFORE presenting to user:

1. Read `document_requirements` from `context/session-context.json`
2. For EACH generated document:
   - Parse all section headings in the generated content
   - Confirm ALL items in `required_sections` are present
   - Confirm NONE of the `excluded_sections` appear
   - Confirm ALL `specific_content` requests are addressed
   - Verify approximate length matches `detail_level`
3. If verification PASSES: fire `on_delivery_complete` hook
4. If verification FAILS:
   - Log gaps in `context/session-context.json` → `validation_log[]`
   - Regenerate ONLY the missing/incorrect sections
   - Re-package the document
   - Re-verify until all checks pass

Present verification summary to user:
```
✅ VERIFICATION RESULT:
• Required sections: [X/X] present
• Excluded sections: [X] confirmed absent
• Specific content: [X/X] addressed
• Detail level: [matches/adjusted]
• Status: PASS
```

Fire `on_delivery_complete` hook when all checks pass.
