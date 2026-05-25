#!/usr/bin/env python3
"""Generate a Word (.docx) test case report from distributed_tests.json."""

import json
import sys
import os
from datetime import datetime

try:
    from docx import Document
    from docx.shared import Pt, RGBColor, Inches, Cm
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
    from docx.oxml.ns import qn
    from docx.oxml import OxmlElement
except ImportError:
    print("python-docx not found. Installing...")
    import subprocess
    subprocess.check_call([sys.executable, "-m", "pip", "install", "python-docx", "--quiet"])
    from docx import Document
    from docx.shared import Pt, RGBColor, Inches, Cm
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
    from docx.oxml.ns import qn
    from docx.oxml import OxmlElement


# ── Color palette (matches Excel report theme) ──────────────────────────────
DARK_NAVY   = RGBColor(0x0D, 0x1B, 0x2A)
TEAL        = RGBColor(0x00, 0x8B, 0x8B)
LIGHT_TEAL  = RGBColor(0xE0, 0xF7, 0xF7)
WHITE       = RGBColor(0xFF, 0xFF, 0xFF)
LIGHT_GRAY  = RGBColor(0xF5, 0xF5, 0xF5)
MID_GRAY    = RGBColor(0xCC, 0xCC, 0xCC)
DARK_TEXT   = RGBColor(0x1A, 0x1A, 0x2E)

TECHNIQUE_COLORS = {
    "Positive":         RGBColor(0xE8, 0xF5, 0xE9),
    "Negative":         RGBColor(0xFF, 0xEB, 0xEE),
    "BVA":              RGBColor(0xE3, 0xF2, 0xFD),
    "EP":               RGBColor(0xF3, 0xE5, 0xF5),
    "Decision Table":   RGBColor(0xFF, 0xF9, 0xC4),
    "State Transition": RGBColor(0xFB, 0xE9, 0xE7),
    "Security":         RGBColor(0xFC, 0xE4, 0xEC),
    "Edge Case":        RGBColor(0xE8, 0xEA, 0xF6),
}

PRIORITY_COLORS = {
    "High":   RGBColor(0xFF, 0xCC, 0xBC),
    "Medium": RGBColor(0xFF, 0xF9, 0xC4),
    "Low":    RGBColor(0xDC, 0xED, 0xC8),
}


def set_cell_bg(cell, color: RGBColor):
    """Set background color of a table cell."""
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    hex_color = f"{color.rgb:06X}"
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_color)
    tcPr.append(shd)


def set_cell_font(cell, bold=False, color: RGBColor = None, size: int = None):
    for para in cell.paragraphs:
        for run in para.runs:
            if bold:
                run.bold = True
            if color:
                run.font.color.rgb = color
            if size:
                run.font.size = Pt(size)


def add_header_row(table, headers: list, bg: RGBColor = None, font_color: RGBColor = None):
    row = table.rows[0]
    for i, header in enumerate(headers):
        cell = row.cells[i]
        cell.text = header
        if bg:
            set_cell_bg(cell, bg)
        para = cell.paragraphs[0]
        run = para.runs[0] if para.runs else para.add_run(header)
        run.bold = True
        if font_color:
            run.font.color.rgb = font_color
        run.font.size = Pt(9)
        para.alignment = WD_ALIGN_PARAGRAPH.CENTER


def add_data_row(table, values: list, row_idx: int, bg: RGBColor = None):
    row = table.add_row()
    for i, val in enumerate(values):
        cell = row.cells[i]
        cell.text = str(val) if val is not None else ""
        if bg:
            set_cell_bg(cell, bg)
        para = cell.paragraphs[0]
        for run in para.runs:
            run.font.size = Pt(8)


def add_heading(doc, text: str, level: int = 1):
    para = doc.add_heading(text, level=level)
    for run in para.runs:
        run.font.color.rgb = DARK_NAVY
    return para


def add_info_row(table, label: str, value: str):
    row = table.add_row()
    label_cell = row.cells[0]
    value_cell = row.cells[1]
    label_cell.text = label
    value_cell.text = str(value)
    set_cell_bg(label_cell, LIGHT_TEAL)
    for para in label_cell.paragraphs:
        for run in para.runs:
            run.bold = True
            run.font.size = Pt(9)
            run.font.color.rgb = DARK_NAVY
    for para in value_cell.paragraphs:
        for run in para.runs:
            run.font.size = Pt(9)


def build_summary_section(doc, data: dict):
    meta = data.get("metadata", {})
    summary = data.get("summary", {})
    test_cases = data.get("test_cases", [])

    add_heading(doc, "Summary", level=1)

    # Project info table
    info_table = doc.add_table(rows=1, cols=2)
    info_table.style = "Table Grid"
    info_table.columns[0].width = Inches(2.0)
    info_table.columns[1].width = Inches(4.5)

    hdr = info_table.rows[0]
    hdr.cells[0].text = "Field"
    hdr.cells[1].text = "Value"
    set_cell_bg(hdr.cells[0], DARK_NAVY)
    set_cell_bg(hdr.cells[1], DARK_NAVY)
    for cell in hdr.cells:
        for para in cell.paragraphs:
            for run in para.runs:
                run.bold = True
                run.font.color.rgb = WHITE
                run.font.size = Pt(9)

    fields = [
        ("Project Name",         meta.get("project_name", "N/A")),
        ("Sprint / Release",     meta.get("sprint", "N/A")),
        ("Base URL",             meta.get("base_url", "N/A")),
        ("Auth Type",            meta.get("auth_type", "N/A")),
        ("Distribution Strategy",meta.get("distribution_strategy", "N/A")),
        ("Total Test Cases",     str(len(test_cases))),
        ("Generated At",         meta.get("generated_at", datetime.now().strftime("%Y-%m-%d %H:%M"))),
    ]
    for label, value in fields:
        add_info_row(info_table, label, value)

    doc.add_paragraph()

    # Technique breakdown
    add_heading(doc, "Test Cases by Technique", level=2)
    by_technique = summary.get("by_technique", {})
    total = len(test_cases)

    tech_table = doc.add_table(rows=1, cols=3)
    tech_table.style = "Table Grid"
    hdr = tech_table.rows[0]
    headers = ["Technique", "Count", "% of Total"]
    for i, h in enumerate(headers):
        hdr.cells[i].text = h
        set_cell_bg(hdr.cells[i], TEAL)
        for para in hdr.cells[i].paragraphs:
            for run in para.runs:
                run.bold = True
                run.font.color.rgb = WHITE
                run.font.size = Pt(9)
                para.alignment = WD_ALIGN_PARAGRAPH.CENTER

    for technique, count in sorted(by_technique.items(), key=lambda x: -x[1]):
        row = tech_table.add_row()
        pct = f"{(count / total * 100):.1f}%" if total else "0%"
        row.cells[0].text = technique
        row.cells[1].text = str(count)
        row.cells[2].text = pct
        bg = TECHNIQUE_COLORS.get(technique, LIGHT_GRAY)
        set_cell_bg(row.cells[0], bg)
        set_cell_bg(row.cells[1], LIGHT_GRAY)
        set_cell_bg(row.cells[2], LIGHT_GRAY)
        for cell in row.cells:
            for para in cell.paragraphs:
                for run in para.runs:
                    run.font.size = Pt(9)

    doc.add_paragraph()

    # Member distribution
    add_heading(doc, "Test Cases by Team Member", level=2)
    by_member = summary.get("by_member", {})

    member_table = doc.add_table(rows=1, cols=3)
    member_table.style = "Table Grid"
    hdr = member_table.rows[0]
    headers = ["Team Member", "Count", "% of Total"]
    for i, h in enumerate(headers):
        hdr.cells[i].text = h
        set_cell_bg(hdr.cells[i], DARK_NAVY)
        for para in hdr.cells[i].paragraphs:
            for run in para.runs:
                run.bold = True
                run.font.color.rgb = WHITE
                run.font.size = Pt(9)

    for member, count in sorted(by_member.items(), key=lambda x: -x[1]):
        row = member_table.add_row()
        pct = f"{(count / total * 100):.1f}%" if total else "0%"
        row.cells[0].text = member
        row.cells[1].text = str(count)
        row.cells[2].text = pct
        for cell in row.cells:
            for para in cell.paragraphs:
                for run in para.runs:
                    run.font.size = Pt(9)

    doc.add_page_break()


def build_test_cases_section(doc, test_cases: list, title: str = "All Test Cases"):
    add_heading(doc, title, level=1)

    if not test_cases:
        doc.add_paragraph("No test cases found.")
        return

    columns = [
        ("TC ID",         0.9),
        ("Title",         2.5),
        ("US",            0.5),
        ("Endpoint",      1.5),
        ("Technique",     1.0),
        ("Priority",      0.6),
        ("Preconditions", 1.4),
        ("Steps",         2.0),
        ("Test Data",     1.4),
        ("Expected",      1.8),
        ("Status Code",   0.7),
        ("Assigned QA",   0.9),
    ]

    col_names = [c[0] for c in columns]
    col_widths = [Inches(c[1]) for c in columns]

    table = doc.add_table(rows=1, cols=len(columns))
    table.style = "Table Grid"

    for i, (name, width) in enumerate(zip(col_names, col_widths)):
        table.columns[i].width = width
        cell = table.rows[0].cells[i]
        cell.text = name
        set_cell_bg(cell, DARK_NAVY)
        for para in cell.paragraphs:
            for run in para.runs:
                run.bold = True
                run.font.color.rgb = WHITE
                run.font.size = Pt(8)
            para.alignment = WD_ALIGN_PARAGRAPH.CENTER

    for tc in test_cases:
        row = table.add_row()

        technique = tc.get("Test_Type", "")
        priority  = tc.get("Priority", "")

        values = [
            tc.get("TC_ID", ""),
            tc.get("Title", ""),
            tc.get("US_ID", ""),
            tc.get("Endpoint", ""),
            technique,
            priority,
            tc.get("Preconditions", ""),
            tc.get("Test_Steps", ""),
            tc.get("Test_Data", ""),
            tc.get("Expected_Result", ""),
            tc.get("Expected_Status_Code", ""),
            tc.get("Assigned_QA", ""),
        ]

        bg = TECHNIQUE_COLORS.get(technique, LIGHT_GRAY)

        for i, val in enumerate(values):
            cell = row.cells[i]
            cell.text = str(val) if val is not None else ""
            set_cell_bg(cell, bg)
            for para in cell.paragraphs:
                for run in para.runs:
                    run.font.size = Pt(7)

        # Override priority cell color
        priority_bg = PRIORITY_COLORS.get(priority)
        if priority_bg:
            set_cell_bg(row.cells[5], priority_bg)

    doc.add_page_break()


def build_member_sections(doc, test_cases: list, members: list):
    add_heading(doc, "Test Cases by Team Member", level=1)

    by_member = {}
    for tc in test_cases:
        member = tc.get("Assigned_QA", "Unassigned")
        by_member.setdefault(member, []).append(tc)

    for member in members:
        member_tcs = by_member.get(member, [])
        if not member_tcs:
            continue

        add_heading(doc, f"{member}  ({len(member_tcs)} tests)", level=2)
        build_test_cases_section(doc, member_tcs, title="")

    # Catch unassigned
    unassigned = by_member.get("Unassigned", [])
    if unassigned:
        add_heading(doc, f"Unassigned  ({len(unassigned)} tests)", level=2)
        build_test_cases_section(doc, unassigned, title="")


def build_techniques_guide(doc):
    add_heading(doc, "Test Techniques Reference Guide", level=1)

    techniques = [
        (
            "Positive Testing",
            "Validates that the system works correctly under normal, expected conditions.",
            "Test the happy path: valid inputs, correct auth, expected workflow.",
        ),
        (
            "Negative Testing",
            "Confirms the system handles invalid or unexpected input gracefully.",
            "Submit missing required fields, wrong types, or malformed data.",
        ),
        (
            "Boundary Value Analysis (BVA)",
            "Tests at the edges of valid input ranges where bugs most often occur.",
            "For a field with min=1, max=100: test 0, 1, 2, 99, 100, 101.",
        ),
        (
            "Equivalence Partitioning (EP)",
            "Divides inputs into partitions where all values should behave the same.",
            "One test per valid partition, one test per invalid partition.",
        ),
        (
            "Decision Table Testing",
            "Tests every combination of business conditions that lead to different outcomes.",
            "Map condition combinations → expected actions; one test per column.",
        ),
        (
            "State Transition Testing",
            "Validates all transitions between system states, both valid and invalid.",
            "Test every allowed state change and verify blocked transitions are rejected.",
        ),
        (
            "Security Testing",
            "Probes for vulnerabilities: injection, auth bypass, IDOR, and data leakage.",
            "SQL injection, XSS payloads, missing auth headers, accessing other users' data.",
        ),
        (
            "Edge Case Testing",
            "Targets unusual but plausible scenarios that often reveal hidden bugs.",
            "Unicode in text fields, empty strings, max-length values, concurrent requests.",
        ),
    ]

    for name, description, example in techniques:
        add_heading(doc, name, level=2)
        doc.add_paragraph(description)
        p = doc.add_paragraph()
        run = p.add_run("Example: ")
        run.bold = True
        run.font.size = Pt(9)
        p.add_run(example).font.size = Pt(9)
        doc.add_paragraph()


def generate_word(input_path: str, output_path: str):
    with open(input_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    test_cases = data.get("test_cases", [])
    meta = data.get("metadata", {})
    members = meta.get("team_members", [])

    if not test_cases:
        print("ERROR: No test cases found in input JSON.")
        sys.exit(1)

    doc = Document()

    # Page margins
    for section in doc.sections:
        section.top_margin    = Cm(1.5)
        section.bottom_margin = Cm(1.5)
        section.left_margin   = Cm(1.5)
        section.right_margin  = Cm(1.5)

    # Default font
    doc.styles["Normal"].font.name = "Calibri"
    doc.styles["Normal"].font.size = Pt(9)

    # Cover page
    doc.add_paragraph()
    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = title.add_run(meta.get("project_name", "API Test Cases"))
    run.bold = True
    run.font.size = Pt(24)
    run.font.color.rgb = DARK_NAVY

    subtitle = doc.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = subtitle.add_run("Test Case Report")
    run.font.size = Pt(16)
    run.font.color.rgb = TEAL

    doc.add_paragraph()
    info = doc.add_paragraph()
    info.alignment = WD_ALIGN_PARAGRAPH.CENTER
    sprint = meta.get("sprint", "")
    date   = meta.get("generated_at", datetime.now().strftime("%Y-%m-%d"))
    run = info.add_run(f"{sprint}  |  {date}  |  {len(test_cases)} test cases")
    run.font.size = Pt(11)
    run.font.color.rgb = MID_GRAY

    doc.add_page_break()

    # Sections
    build_summary_section(doc, data)
    build_test_cases_section(doc, test_cases)
    build_member_sections(doc, test_cases, members)
    build_techniques_guide(doc)

    doc.save(output_path)
    size_kb = os.path.getsize(output_path) // 1024
    print(f"SUCCESS: {output_path}  ({size_kb} KB,  {len(test_cases)} test cases)")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python generate_word.py <input_json> <output_docx>")
        sys.exit(1)
    generate_word(sys.argv[1], sys.argv[2])
