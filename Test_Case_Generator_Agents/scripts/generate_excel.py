#!/usr/bin/env python3
"""
Dynamic API Test Case Excel Generator
Reads test case data from JSON and produces a professional workbook
matching the Codmie QA house style.

Usage: python generate_excel.py <input.json> <output.xlsx>
"""

import json
import sys
import os
from datetime import datetime
from pathlib import Path

def _p(msg):
    """Print safely on Windows (cp1252) by stripping non-encodable chars."""
    try:
        print(msg)
    except UnicodeEncodeError:
        print(msg.encode(sys.stdout.encoding, errors="replace").decode(sys.stdout.encoding))

try:
    import openpyxl
    from openpyxl.styles import PatternFill, Font, Alignment, Border, Side, GradientFill
    from openpyxl.utils import get_column_letter
    from openpyxl.worksheet.datavalidation import DataValidation
except ImportError:
    import subprocess
    subprocess.check_call([sys.executable, "-m", "pip", "install", "openpyxl", "--quiet"])
    import openpyxl
    from openpyxl.styles import PatternFill, Font, Alignment, Border, Side
    from openpyxl.utils import get_column_letter
    from openpyxl.worksheet.datavalidation import DataValidation

# ── Colour palette (matches existing Codmie style) ───────────────────────────
DARK_NAVY   = "1F2D3D"
MID_BLUE    = "2E4057"
ACCENT_BLUE = "048A81"
LIGHT_TEAL  = "54C6EB"
HEADER_BG   = "1A3A4A"
ROW_EVEN    = "EAF4F4"
ROW_ODD     = "FFFFFF"

PASS_GREEN  = "27AE60"
FAIL_RED    = "E74C3C"
SKIP_GRAY   = "95A5A6"

US_DEFAULT_COLORS = [
    "D6EAF8", "D5F5E3", "FCF3CF", "FDEDEC",
    "F4ECF7", "FDEBD0", "E8F8F5", "FDF2E9",
    "E8EAF6", "FFF3E0", "F3E5F5", "E0F2F1",
]

# ── Helper styles ─────────────────────────────────────────────────────────────
thin  = Side(style="thin",   color="B0BEC5")
thick = Side(style="medium", color="78909C")
border_thin  = Border(left=thin,  right=thin,  top=thin,  bottom=thin)
border_thick = Border(left=thick, right=thick, top=thick, bottom=thick)

def hdr_font(size=11, bold=True, color="FFFFFF"):
    return Font(name="Calibri", size=size, bold=bold, color=color)

def cell_font(size=10, bold=False, color="1A1A2E"):
    return Font(name="Calibri", size=size, bold=bold, color=color)

def fill(hex_color):
    return PatternFill("solid", fgColor=hex_color)

def wrap_center(cell):
    cell.alignment = Alignment(wrap_text=True, vertical="center", horizontal="center")

def wrap_left(cell):
    cell.alignment = Alignment(wrap_text=True, vertical="center", horizontal="left")

def wrap_top_left(cell):
    cell.alignment = Alignment(wrap_text=True, vertical="top", horizontal="left")

# ── Column spec ───────────────────────────────────────────────────────────────
COLS = [
    ("TC ID",                16),
    ("User Story",           12),
    ("Test Case Title",      38),
    ("Endpoint",             28),
    ("Method",               10),
    ("Preconditions",        32),
    ("Test Data / Request",  48),
    ("Expected Status",      14),
    ("Expected Behavior",    46),
    ("Test Type",            16),
    ("Priority",             11),
    ("Assigned QA",          14),
    ("Result",               14),
    ("Comments",             30),
]

METHOD_COLORS = {
    "POST": "1ABC9C", "GET": "3498DB", "PUT": "E67E22",
    "DELETE": "E74C3C", "PATCH": "9B59B6"
}
TYPE_COLORS = {
    "Positive":         "D5F5E3",
    "Negative":         "FDEDEC",
    "BVA":              "EAF4FB",
    "EP":               "FEF9E7",
    "Decision Table":   "FCF3CF",
    "State Transition": "F9F0FF",
    "Security":         "F9EBEA",
    "Edge Case":        "EAFAF1",
}
PRIORITY_COLORS = {"High": "E74C3C", "Medium": "E67E22", "Low": "27AE60"}
RESULT_COLORS   = {"Pass": "27AE60", "Fail": "E74C3C", "Blocked": "8E44AD",
                   "Skipped": "95A5A6", "Not Executed": "7F8C8D"}


def _write_sheet_header(ws, title, subtitle=""):
    """Write the 2-row title banner common to all sheets."""
    ws.sheet_view.showGridLines = False
    num_cols = len(COLS)
    last = get_column_letter(num_cols)

    ws.merge_cells(f"A1:{last}1")
    c = ws["A1"]
    c.value = title
    c.font  = Font(name="Calibri", size=16, bold=True, color="FFFFFF")
    c.fill  = fill(HEADER_BG)
    c.alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[1].height = 36

    ws.merge_cells(f"A2:{last}2")
    c = ws["A2"]
    c.value = subtitle or f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}"
    c.font  = Font(name="Calibri", size=9, color="AAAAAA")
    c.fill  = fill("2A2A2A")
    c.alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[2].height = 18


def _write_col_headers(ws, row=3):
    """Write the column header row."""
    for col_idx, (header, width) in enumerate(COLS, 1):
        letter = get_column_letter(col_idx)
        ws.column_dimensions[letter].width = width
        cell = ws.cell(row=row, column=col_idx, value=header)
        cell.font      = hdr_font(10)
        cell.fill      = fill(ACCENT_BLUE)
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border    = border_thick
    ws.row_dimensions[row].height = 28
    ws.freeze_panes = f"A{row + 1}"
    ws.auto_filter.ref = f"A{row}:{get_column_letter(len(COLS))}{row}"


def _write_tc_row(ws, row_idx, tc, us_row_colors, us_colors):
    """Write one test case row with all styling."""
    us         = tc[1] if len(tc) > 1 else "US_?"
    base_color = us_row_colors.get(us, "FFFFFF")
    ws.row_dimensions[row_idx].height = 55

    for col_idx, value in enumerate(tc, 1):
        # Pad tuple if shorter than expected
        if col_idx > 14:
            break
        cell = ws.cell(row=row_idx, column=col_idx, value=value)
        cell.border = border_thin
        cell.fill   = fill(base_color)

        if col_idx == 1:   # TC ID
            cell.font      = Font(name="Calibri", size=10, bold=True, color=DARK_NAVY)
            cell.alignment = Alignment(horizontal="center", vertical="center")

        elif col_idx == 2:  # User Story
            cell.fill      = fill(us_colors.get(us, base_color))
            cell.font      = Font(name="Calibri", size=10, bold=True, color=DARK_NAVY)
            cell.alignment = Alignment(horizontal="center", vertical="center")

        elif col_idx == 3:  # Title
            cell.font      = Font(name="Calibri", size=10)
            cell.alignment = Alignment(wrap_text=True, vertical="center", horizontal="left")

        elif col_idx == 4:  # Endpoint
            cell.font      = Font(name="Courier New", size=9, bold=True, color="1A5276")
            cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

        elif col_idx == 5:  # Method
            m_color = METHOD_COLORS.get(str(value).upper(), "AAAAAA")
            cell.fill      = fill(m_color)
            cell.font      = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
            cell.alignment = Alignment(horizontal="center", vertical="center")

        elif col_idx in (6, 14):  # Preconditions, Comments
            cell.font      = Font(name="Calibri", size=9, color="424242")
            cell.alignment = Alignment(wrap_text=True, vertical="top", horizontal="left")

        elif col_idx == 7:  # Test Data
            cell.font      = Font(name="Courier New", size=9, color="1B2631")
            cell.alignment = Alignment(wrap_text=True, vertical="top", horizontal="left")

        elif col_idx == 8:  # Expected Status
            s = str(value)
            if s.startswith("2"):   s_color = "27AE60"
            elif s.startswith("4"): s_color = "E74C3C"
            elif s.startswith("5"): s_color = "8E44AD"
            else:                   s_color = "7F8C8D"
            cell.fill      = fill(s_color)
            cell.font      = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
            cell.alignment = Alignment(horizontal="center", vertical="center")

        elif col_idx == 9:  # Expected Behavior
            cell.font      = Font(name="Calibri", size=9, color="1A1A2E")
            cell.alignment = Alignment(wrap_text=True, vertical="top", horizontal="left")

        elif col_idx == 10:  # Test Type
            t_color = TYPE_COLORS.get(str(value), "FFFFFF")
            cell.fill      = fill(t_color)
            cell.font      = Font(name="Calibri", size=10, bold=True, color="1A1A2E")
            cell.alignment = Alignment(horizontal="center", vertical="center")

        elif col_idx == 11:  # Priority
            p_color = PRIORITY_COLORS.get(str(value), "999999")
            cell.fill      = fill(p_color)
            cell.font      = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
            cell.alignment = Alignment(horizontal="center", vertical="center")

        elif col_idx == 12:  # Assigned QA
            cell.font      = Font(name="Calibri", size=10, bold=True, color="1A1A2E")
            cell.alignment = Alignment(horizontal="center", vertical="center")

        elif col_idx == 13:  # Result
            result = str(value) if value else "—"
            r_color = RESULT_COLORS.get(result, "7F8C8D")
            if result and result != "—":
                cell.fill = fill(f"{r_color}20")  # light tint
            cell.font      = Font(name="Calibri", size=10, color=r_color, italic=(result == "—"))
            cell.alignment = Alignment(horizontal="center", vertical="center")
            if result == "—":
                cell.value = "—"


def build_summary_sheet(wb, data):
    """Create the Summary overview sheet."""
    ws = wb.create_sheet("Summary", 0)
    meta    = data.get("metadata", {})
    summary = data.get("summary", {})
    tcs     = data.get("test_cases", [])

    project   = meta.get("project", "API Test Suite")
    base_url  = meta.get("base_url", "—")
    auth      = meta.get("auth_type", "—")
    user_story = meta.get("user_story", "—")[:120]
    gen_at    = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    ws.sheet_view.showGridLines = False
    # Title banner
    ws.merge_cells("A1:F1")
    c = ws["A1"]
    c.value = f"{project}  —  API Test Cases Report"
    c.font  = Font(name="Calibri", size=18, bold=True, color="FFFFFF")
    c.fill  = fill(HEADER_BG)
    c.alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[1].height = 42

    ws.merge_cells("A2:F2")
    c = ws["A2"]
    c.value = f"Generated: {gen_at}   |   {base_url}   |   Auth: {auth}"
    c.font  = Font(name="Calibri", size=9, color="AAAAAA")
    c.fill  = fill("2A2A2A")
    c.alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[2].height = 18

    row = 4

    # ── Project info block ────────────────────────────────────────────────────
    def info_row(label, value, r):
        ws.cell(r, 1, label).font  = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
        ws.cell(r, 1).fill         = fill(MID_BLUE)
        ws.cell(r, 1).alignment    = Alignment(horizontal="left", vertical="center", indent=1)
        ws.cell(r, 1).border       = border_thin
        ws.merge_cells(f"B{r}:F{r}")
        ws.cell(r, 2, value).font  = Font(name="Calibri", size=10, color="1A1A2E")
        ws.cell(r, 2).fill         = fill("F4F6F7")
        ws.cell(r, 2).alignment    = Alignment(horizontal="left", vertical="center",
                                               indent=1, wrap_text=True)
        ws.cell(r, 2).border       = border_thin
        ws.row_dimensions[r].height = 20

    info_row("User Story",   user_story,              row);     row += 1
    info_row("Base URL",     base_url,                row);     row += 1
    info_row("Auth Type",    auth,                    row);     row += 1
    info_row("Generated On", gen_at,                  row);     row += 1
    info_row("QA Team",      ", ".join(meta.get("team_members", [])), row); row += 1
    info_row("Strategy",     meta.get("distribution_strategy", "—"), row); row += 2

    # ── Total banner ──────────────────────────────────────────────────────────
    ws.merge_cells(f"A{row}:F{row}")
    c = ws[f"A{row}"]
    c.value = f"TOTAL TEST CASES:  {len(tcs)}"
    c.font  = Font(name="Calibri", size=14, bold=True, color="FFFFFF")
    c.fill  = fill(ACCENT_BLUE)
    c.alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[row].height = 32
    row += 2

    # ── By technique ─────────────────────────────────────────────────────────
    by_technique = {}
    for tc in tcs:
        t = tc[9] if len(tc) > 9 else "Unknown"
        by_technique[t] = by_technique.get(t, 0) + 1

    headers = ["Testing Technique", "Count", "% of Total"]
    for ci, h in enumerate(headers, 1):
        c = ws.cell(row, ci, h)
        c.font = hdr_font(10); c.fill = fill(DARK_NAVY)
        c.alignment = Alignment(horizontal="center", vertical="center"); c.border = border_thin
    ws.row_dimensions[row].height = 22; row += 1

    technique_order = ["Positive","Negative","BVA","EP","Decision Table",
                       "State Transition","Security","Edge Case"]
    for t in technique_order + [k for k in by_technique if k not in technique_order]:
        cnt = by_technique.get(t, 0)
        if cnt == 0:
            continue
        pct = f"{cnt/len(tcs)*100:.1f}%" if tcs else "0%"
        t_fill = TYPE_COLORS.get(t, "F0F0F0")
        for ci, val in enumerate([t, cnt, pct], 1):
            c = ws.cell(row, ci, val)
            c.fill = fill(t_fill); c.font = Font(name="Calibri", size=10)
            c.alignment = Alignment(horizontal="center", vertical="center"); c.border = border_thin
        row += 1

    row += 1

    # ── By team member ────────────────────────────────────────────────────────
    by_member = {}
    for tc in tcs:
        m = tc[11] if len(tc) > 11 else "Unassigned"
        by_member[m] = by_member.get(m, 0) + 1

    for ci, h in enumerate(["Team Member", "Test Count", "% of Total"], 1):
        c = ws.cell(row, ci, h)
        c.font = hdr_font(10); c.fill = fill(DARK_NAVY)
        c.alignment = Alignment(horizontal="center", vertical="center"); c.border = border_thin
    ws.row_dimensions[row].height = 22; row += 1

    member_palette = ["D6EAF8","D5F5E3","FCF3CF","FDEDEC","F4ECF7","FDEBD0"]
    for mi, (member, cnt) in enumerate(sorted(by_member.items())):
        pct = f"{cnt/len(tcs)*100:.1f}%" if tcs else "0%"
        mc  = member_palette[mi % len(member_palette)]
        for ci, val in enumerate([member, cnt, pct], 1):
            c = ws.cell(row, ci, val)
            c.fill = fill(mc); c.font = Font(name="Calibri", size=10, bold=(ci == 1))
            c.alignment = Alignment(horizontal="center", vertical="center"); c.border = border_thin
        row += 1

    # Column widths
    ws.column_dimensions["A"].width = 22
    ws.column_dimensions["B"].width = 16
    ws.column_dimensions["C"].width = 14
    for col in ["D","E","F"]:
        ws.column_dimensions[col].width = 16

    return ws


def build_all_tc_sheet(wb, data, us_row_colors, us_colors):
    """Create the All Test Cases sheet."""
    ws  = wb.create_sheet("All Test Cases")
    tcs = data.get("test_cases", [])
    meta = data.get("metadata", {})

    project = meta.get("project", "API Test Suite")
    _write_sheet_header(ws, f"{project} — All Test Cases",
                        f"Total: {len(tcs)} test cases  |  Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    _write_col_headers(ws, row=3)

    # Data validation for Result column
    dv = DataValidation(type="list",
                        formula1='"Pass,Fail,Blocked,Skipped,Not Executed"',
                        allow_blank=True)
    dv.sqref = f"M4:M{len(tcs) + 3}"
    ws.add_data_validation(dv)

    for r_off, tc in enumerate(tcs, 4):
        _write_tc_row(ws, r_off, tc, us_row_colors, us_colors)

    return ws


def build_member_sheet(wb, member, tcs, us_row_colors, us_colors, sheet_bg):
    """Create a per-QA member sheet."""
    ws = wb.create_sheet(member)
    member_tcs = [tc for tc in tcs if len(tc) > 11 and tc[11] == member]

    _write_sheet_header(ws, f"Test Cases — {member}",
                        f"{len(member_tcs)} assigned tests  |  Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    _write_col_headers(ws, row=3)

    for r_off, tc in enumerate(member_tcs, 4):
        _write_tc_row(ws, r_off, tc, us_row_colors, us_colors)

    return ws


def build_techniques_guide(wb):
    """Reference sheet explaining each testing technique."""
    ws = wb.create_sheet("Test Techniques Guide")
    ws.sheet_view.showGridLines = False

    ws.merge_cells("A1:D1")
    c = ws["A1"]; c.value = "TESTING TECHNIQUES REFERENCE GUIDE"
    c.font = Font(name="Calibri", size=15, bold=True, color="FFFFFF")
    c.fill = fill(HEADER_BG); c.alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[1].height = 36

    techniques = [
        ("Boundary Value Analysis (BVA)", "EAF4FB",
         "Tests values at the exact boundaries of valid/invalid ranges to catch off-by-one errors.",
         "Use when a field has a numeric range or length constraint (e.g. password 8–64 chars).",
         "• min-1 → fail   • min → pass   • min+1 → pass\n• max-1 → pass   • max → pass   • max+1 → fail"),

        ("Equivalence Partitioning (EP)", "FEF9E7",
         "Groups inputs into partitions where all values are expected to behave identically. Test one value per partition.",
         "Use when inputs can be grouped (valid email formats, invalid email formats, etc.).",
         "• Valid partition: 1 representative test\n• Invalid partition: 1 representative per invalid class\n• Empty/null partition: always test"),

        ("Decision Table Testing", "FCF3CF",
         "Systematically tests all meaningful combinations of conditions that affect the outcome.",
         "Use when multiple conditions combine to produce different results (auth + body + resource exist).",
         "Condition A | Condition B | Expected\n  valid      |   valid     |   201\n  valid      |   invalid   |   400\n  no token   |   any       |   401"),

        ("State Transition Testing", "F9F0FF",
         "Tests system behavior as it moves between defined states, including invalid transitions.",
         "Use when a resource has lifecycle states (PENDING → CONFIRMED → FINISHED).",
         "• Valid:   PENDING → CONFIRMED → 200\n• Invalid: FINISHED → CANCELLED → 400\n• Each state: verify allowed operations"),

        ("Security Testing", "F9EBEA",
         "Tests the API against common attack vectors to ensure inputs are sanitized and auth is enforced.",
         "Apply to EVERY endpoint. Never skip security tests.",
         "• SQL injection: ' OR '1'='1\n• XSS: <script>alert(1)</script>\n• No-token → 401\n• Expired token → 401\n• Other user's data → 403 (IDOR)"),

        ("Negative Testing", "FDEDEC",
         "Verifies the system handles invalid inputs and unexpected scenarios gracefully with correct errors.",
         "Apply to every required field and every endpoint.",
         "• Missing required field → 400\n• Wrong data type → 400\n• Invalid enum value → 400\n• Empty body → 400"),

        ("Edge Case Testing", "EAFAF1",
         "Tests unusual or extreme scenarios that might not be covered by systematic techniques.",
         "Use to supplement other techniques, targeting likely failure points.",
         "• Unicode chars in name fields\n• Whitespace-only strings\n• Concurrent requests (race conditions)\n• Page beyond total → empty array"),

        ("Positive Testing", "D5F5E3",
         "Verifies the happy path — the system works correctly with all valid inputs.",
         "Always start here. Ensure the primary use case works before testing edge cases.",
         "• All required fields valid → 200/201\n• All optional fields present → verify response\n• All optional fields omitted → verify defaults"),
    ]

    row = 3
    for name, color, desc, when, examples in techniques:
        # Technique header
        ws.merge_cells(f"A{row}:D{row}")
        c = ws[f"A{row}"]; c.value = f"  {name}"
        c.font = Font(name="Calibri", size=12, bold=True, color=DARK_NAVY)
        c.fill = fill(color); c.alignment = Alignment(horizontal="left", vertical="center", indent=1)
        c.border = border_thick; ws.row_dimensions[row].height = 26; row += 1

        for label, content, height in [("Description", desc, 40), ("When to Use", when, 40), ("Examples", examples, 70)]:
            ws[f"A{row}"] = label
            ws[f"A{row}"].font   = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
            ws[f"A{row}"].fill   = fill(MID_BLUE)
            ws[f"A{row}"].border = border_thin
            ws[f"A{row}"].alignment = Alignment(horizontal="left", vertical="top", indent=1)
            ws.merge_cells(f"B{row}:D{row}")
            ws[f"B{row}"] = content
            ws[f"B{row}"].font   = Font(name="Calibri" if label != "Examples" else "Courier New", size=9)
            ws[f"B{row}"].fill   = fill("F8F9FA")
            ws[f"B{row}"].border = border_thin
            ws[f"B{row}"].alignment = Alignment(wrap_text=True, vertical="top", horizontal="left", indent=1)
            ws.row_dimensions[row].height = height; row += 1

        row += 1

    ws.column_dimensions["A"].width = 18
    ws.column_dimensions["B"].width = 38
    ws.column_dimensions["C"].width = 20
    ws.column_dimensions["D"].width = 20
    return ws


def generate(input_path: str, output_path: str):
    with open(input_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    meta = data.get("metadata", {})
    tcs  = data.get("test_cases", [])

    if not tcs:
        print("ERROR: No test cases found in input JSON.", file=sys.stderr)
        sys.exit(1)

    # Build US colour maps
    user_stories   = data.get("user_stories", sorted({tc[1] for tc in tcs if len(tc) > 1}))
    raw_us_colors  = data.get("us_colors", {})
    us_colors      = {}
    for i, us in enumerate(user_stories):
        us_colors[us] = raw_us_colors.get(us, US_DEFAULT_COLORS[i % len(US_DEFAULT_COLORS)])

    # Slightly lighter tint for full-row background
    us_row_colors = {}
    for us, hex_c in us_colors.items():
        r = int(hex_c[0:2], 16); g = int(hex_c[2:4], 16); b = int(hex_c[4:6], 16)
        r2 = min(255, r + (255-r)//2); g2 = min(255, g + (255-g)//2); b2 = min(255, b + (255-b)//2)
        us_row_colors[us] = f"{r2:02X}{g2:02X}{b2:02X}"

    team_members = meta.get("team_members", sorted({tc[11] for tc in tcs if len(tc) > 11}))
    member_palette = ["D6EAF8","D5F5E3","FCF3CF","FDEDEC","F4ECF7","FDEBD0"]

    wb = openpyxl.Workbook()
    wb.remove(wb.active)  # Drop default empty sheet

    print("  Building Summary sheet...")
    build_summary_sheet(wb, data)

    print("  Building All Test Cases sheet...")
    build_all_tc_sheet(wb, data, us_row_colors, us_colors)

    print("  Building per-member sheets...")
    for mi, member in enumerate(team_members):
        sheet_bg = member_palette[mi % len(member_palette)]
        build_member_sheet(wb, member, tcs, us_row_colors, us_colors, sheet_bg)

    print("  Building Test Techniques Guide...")
    build_techniques_guide(wb)

    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    wb.save(output_path)
    size_kb = os.path.getsize(output_path) // 1024
    _p(f"\nDONE  Saved: {output_path}  ({size_kb} KB)")
    _p(f"   Sheets: Summary | All Test Cases | {' | '.join(team_members)} | Test Techniques Guide")
    _p(f"   Total test cases: {len(tcs)}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python generate_excel.py <input.json> <output.xlsx>")
        sys.exit(1)
    if not os.path.exists(sys.argv[1]):
        print(f"ERROR: Input file not found: {sys.argv[1]}", file=sys.stderr)
        sys.exit(1)
    generate(sys.argv[1], sys.argv[2])
