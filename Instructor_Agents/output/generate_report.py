"""
Java & QA Engineering — Junior Interview Prep Guide
Word Document Generator

Reads all batch content files (content_batch1.md through content_batch10.md)
plus the merged_all_topics.md as a fallback, and produces a formatted .docx
with all 50 topics.

Run: python Instructor/output/generate_report.py
  (from the project root: C:/Users/AnuragPandey3/Documents/Codmie)
"""

import re
import os
from datetime import date
from docx import Document
from docx.shared import Pt, RGBColor, Inches, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

# ─── CONFIGURATION ──────────────────────────────────────────────────────────────

SCRIPT_DIR   = os.path.dirname(os.path.abspath(__file__))
OUTPUT_FILE  = os.path.join(SCRIPT_DIR, "report_20260519_001.docx")

# Batch content files in order — these hold the 50 topics across 10 batches
BATCH_FILES = [
    os.path.join(SCRIPT_DIR, f"content_batch{i}.md")
    for i in range(1, 11)
]

# ─── HELPER: PARAGRAPH SHADING ─────────────────────────────────────────────────

def shade_paragraph(para, fill_hex="F0F4FF"):
    """Apply a background fill colour to a paragraph."""
    pPr = para._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"),   "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"),  fill_hex)
    pPr.append(shd)


def shade_code_paragraph(para):
    """Apply light grey background for code block paragraphs."""
    shade_paragraph(para, "F4F4F4")
    for run in para.runs:
        run.font.name = "Courier New"
        run.font.size = Pt(8.5)
        run.font.color.rgb = RGBColor(0x1a, 0x1a, 0x1a)


# ─── HELPER: INLINE FORMATTING ─────────────────────────────────────────────────

def add_inline_paragraph(doc, raw_text, style_name="Normal"):
    """
    Add a paragraph with inline bold (**text**), italic (*text*),
    and inline code (`text`) formatting handled correctly.
    """
    p = doc.add_paragraph(style=style_name)
    # Split on **bold**, *italic*, and `code` markers
    segments = re.split(r"(\*\*[^*]+\*\*|\*[^*]+\*|`[^`]+`)", raw_text)
    for seg in segments:
        if seg.startswith("**") and seg.endswith("**"):
            run = p.add_run(seg[2:-2])
            run.bold = True
        elif seg.startswith("*") and seg.endswith("*") and not seg.startswith("**"):
            run = p.add_run(seg[1:-1])
            run.italic = True
        elif seg.startswith("`") and seg.endswith("`"):
            run = p.add_run(seg[1:-1])
            run.font.name = "Courier New"
            run.font.size = Pt(9)
        else:
            p.add_run(seg)
    return p


# ─── HELPER: TABLE PARSING ─────────────────────────────────────────────────────

def is_table_row(line):
    return line.strip().startswith("|") and line.strip().endswith("|")


def is_separator_row(line):
    return bool(re.match(r"^\|[-| :]+\|$", line.strip()))


def parse_table_rows(lines, start_idx):
    """
    Collect all consecutive table rows starting at start_idx.
    Returns (rows_list, new_index) where rows_list is a list of lists of cell strings.
    """
    rows = []
    i = start_idx
    while i < len(lines) and is_table_row(lines[i].strip()):
        raw = lines[i].strip()
        if not is_separator_row(raw):
            cells = [c.strip() for c in raw.strip("|").split("|")]
            rows.append(cells)
        i += 1
    return rows, i


def add_table_to_doc(doc, rows):
    """Add a formatted table to the document from a list of row lists."""
    if not rows:
        return
    col_count = len(rows[0])
    table = doc.add_table(rows=0, cols=col_count)
    table.style = "Table Grid"

    for row_idx, cells in enumerate(rows):
        row = table.add_row()
        for col_idx, cell_text in enumerate(cells):
            if col_idx < col_count:
                cell = row.cells[col_idx]
                # Strip markdown bold/italic from cell text
                cell_text_clean = re.sub(r"\*\*([^*]+)\*\*", r"\1", cell_text)
                cell_text_clean = re.sub(r"\*([^*]+)\*",   r"\1", cell_text_clean)
                cell_text_clean = re.sub(r"`([^`]+)`",     r"\1", cell_text_clean)
                cell.text = cell_text_clean
                # Bold the header row
                if row_idx == 0:
                    for run in cell.paragraphs[0].runs:
                        run.bold = True
                    cell.paragraphs[0].runs[0].font.size = Pt(9)
                else:
                    for run in cell.paragraphs[0].runs:
                        run.font.size = Pt(9)
    doc.add_paragraph()


# ─── HELPER: CONFUSION BOX ─────────────────────────────────────────────────────

def add_confusion_bullet(doc, text):
    """
    Add a 'confusion point' bullet with a light blue background.
    """
    p = add_inline_paragraph(doc, text.lstrip("-• ").strip())
    shade_paragraph(p, "EBF3FF")
    p.paragraph_format.left_indent  = Inches(0.25)
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after  = Pt(2)


# ─── MAIN DOCUMENT BUILDER ─────────────────────────────────────────────────────

def build_document():
    doc = Document()

    # Page margins
    for section in doc.sections:
        section.top_margin    = Inches(1)
        section.bottom_margin = Inches(1)
        section.left_margin   = Inches(1.2)
        section.right_margin  = Inches(1.2)

    # ── COVER PAGE ──────────────────────────────────────────────────────────────
    doc.add_paragraph()
    doc.add_paragraph()

    title_para = doc.add_heading("Java & QA Engineering", level=0)
    title_para.alignment = WD_ALIGN_PARAGRAPH.CENTER

    subtitle = doc.add_paragraph("Junior Interview Prep Guide")
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    subtitle.runs[0].font.size  = Pt(16)
    subtitle.runs[0].font.bold  = True
    subtitle.runs[0].font.color.rgb = RGBColor(0x44, 0x44, 0x88)

    doc.add_paragraph()

    meta_lines = [
        "Audience:  Junior Developer / Junior QA Engineer",
        "Depth:     Standard explanation with real-world examples",
        "Language:  Java",
        f"Generated: {date.today().strftime('%Y-%m-%d')}",
        "Topics:    50 topics across 10 subject areas",
    ]
    for line in meta_lines:
        p = doc.add_paragraph(line)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.runs[0].font.size  = Pt(11)
        p.runs[0].font.color.rgb = RGBColor(0x55, 0x55, 0x55)

    doc.add_page_break()

    # ── TABLE OF CONTENTS PLACEHOLDER ───────────────────────────────────────────
    toc_heading = doc.add_heading("Table of Contents", level=1)
    toc_heading.alignment = WD_ALIGN_PARAGRAPH.CENTER

    toc_note = doc.add_paragraph(
        "Use Word's built-in References > Update Table of Contents feature "
        "to generate page numbers after opening this document."
    )
    toc_note.runs[0].font.size   = Pt(10)
    toc_note.runs[0].font.italic = True
    toc_note.alignment = WD_ALIGN_PARAGRAPH.CENTER

    doc.add_paragraph()

    # Insert Word's native TOC field
    paragraph = doc.add_paragraph()
    run = paragraph.add_run()
    fldChar_begin = OxmlElement("w:fldChar")
    fldChar_begin.set(qn("w:fldCharType"), "begin")
    instrText = OxmlElement("w:instrText")
    instrText.text = ' TOC \\o "1-2" \\h \\z \\u '
    fldChar_separate = OxmlElement("w:fldChar")
    fldChar_separate.set(qn("w:fldCharType"), "separate")
    fldChar_end = OxmlElement("w:fldChar")
    fldChar_end.set(qn("w:fldCharType"), "end")
    run._r.append(fldChar_begin)
    run._r.append(instrText)
    run._r.append(fldChar_separate)
    run._r.append(fldChar_end)

    doc.add_page_break()

    # ── PROCESS BATCH FILES ─────────────────────────────────────────────────────
    total_topics = 0

    for batch_file in BATCH_FILES:
        if not os.path.exists(batch_file):
            print(f"  [SKIP] {os.path.basename(batch_file)} not found")
            continue

        print(f"  Processing: {os.path.basename(batch_file)}")

        with open(batch_file, "r", encoding="utf-8") as f:
            lines = f.readlines()

        in_code_block    = False
        code_lines       = []
        in_confusion     = False
        i                = 0

        while i < len(lines):
            raw = lines[i].rstrip("\n")
            stripped = raw.strip()

            # ── Code block toggle ──────────────────────────────────────────────
            if stripped.startswith("```"):
                if not in_code_block:
                    in_code_block = True
                    code_lines    = []
                else:
                    in_code_block = False
                    if code_lines:
                        for cl in code_lines:
                            p = doc.add_paragraph(cl)
                            shade_code_paragraph(p)
                        doc.add_paragraph()
                i += 1
                continue

            if in_code_block:
                code_lines.append(raw)
                i += 1
                continue

            # ── Topic banner (═══ lines) ───────────────────────────────────────
            if stripped.startswith("═") and len(stripped) > 10:
                i += 1
                continue

            # ── Topic title line ───────────────────────────────────────────────
            if re.match(r"^TOPIC \d+:", stripped):
                total_topics += 1
                topic_name = re.sub(r"^TOPIC \d+:\s*", "", stripped)
                h = doc.add_heading(topic_name, level=1)
                h.runs[0].font.color.rgb = RGBColor(0x1a, 0x3a, 0x6a)
                in_confusion = False
                i += 1
                continue

            # ── Markdown headings ──────────────────────────────────────────────
            m = re.match(r"^(#{1,4})\s+(.*)", stripped)
            if m:
                level = min(len(m.group(1)) + 1, 4)  # ## -> level 2, ### -> 3, etc.
                text  = m.group(2).strip()
                # Detect "Where Most People Get Confused" section
                in_confusion = "confused" in text.lower() or "confusion" in text.lower()
                h = doc.add_heading(text, level=level)
                i += 1
                continue

            # ── Horizontal rule ────────────────────────────────────────────────
            if re.match(r"^---+$", stripped):
                p = doc.add_paragraph("─" * 55)
                p.runs[0].font.color.rgb = RGBColor(0xcc, 0xcc, 0xcc)
                i += 1
                continue

            # ── Table detection ────────────────────────────────────────────────
            if is_table_row(stripped):
                rows, i = parse_table_rows(lines, i)
                add_table_to_doc(doc, rows)
                continue

            # ── Blank line ─────────────────────────────────────────────────────
            if stripped == "":
                in_confusion = False
                doc.add_paragraph()
                i += 1
                continue

            # ── Bullet points ──────────────────────────────────────────────────
            bullet_m = re.match(r"^[-*]\s+(.*)", stripped)
            if bullet_m:
                bullet_text = bullet_m.group(1)
                if in_confusion:
                    add_confusion_bullet(doc, bullet_text)
                else:
                    p = add_inline_paragraph(doc, bullet_text, style_name="List Bullet")
                i += 1
                continue

            # ── Numbered list ──────────────────────────────────────────────────
            num_m = re.match(r"^\d+\.\s+(.*)", stripped)
            if num_m:
                add_inline_paragraph(doc, num_m.group(1), style_name="List Number")
                i += 1
                continue

            # ── Normal paragraph ───────────────────────────────────────────────
            add_inline_paragraph(doc, stripped)
            i += 1

    # ── Save ─────────────────────────────────────────────────────────────────────
    doc.save(OUTPUT_FILE)
    print(f"\nDone — {total_topics} topics written.")
    print(f"Output: {OUTPUT_FILE}")


if __name__ == "__main__":
    print("Building Java & QA Engineering Junior Interview Prep Guide...")
    print(f"Output path: {OUTPUT_FILE}")
    print()
    build_document()
