import json
import re
import sys
import os

session_dir = "output/session_20260508_120000"

# Read EP_01
with open(f"{session_dir}/temp_ep01.json", "r", encoding="utf-8") as f:
    ep01 = json.load(f)

# Read EP_02 from tool results file
tool_result_path = r"C:\Users\AnuragPandey3\.claude\projects\C--Users-AnuragPandey3-Documents-Test-Case-Generator\6ed8ad81-4200-42d4-b5f6-b3f940da7643\tool-results\toolu_bdrk_01AK579hvamJCxQGKsYAHhHH.json"
with open(tool_result_path, "r", encoding="utf-8") as f:
    tool_data = json.load(f)
ep02_text = tool_data[0]["text"]
ep02 = json.loads(ep02_text)

# Read EP_03
with open(f"{session_dir}/temp_ep03.json", "r", encoding="utf-8") as f:
    ep03 = json.load(f)

# Renumber EP_02: TC_US4_031-093 → TC_US4_035-097 (offset +4)
# EP_01 already used TC_US4_001 through TC_US4_034
ep01_last = 34
ep02_start = int(ep02[0][0].split("_")[-1])
offset = ep01_last - ep02_start + 1  # = 34 - 31 + 1 = 4

def renumber_tc(tc_id, offset):
    match = re.match(r"(TC_US\d+_)(\d+)$", tc_id)
    if match:
        prefix = match.group(1)
        num = int(match.group(2))
        return f"{prefix}{num + offset:03d}"
    return tc_id

for tc in ep02:
    tc[0] = renumber_tc(tc[0], offset)

# Combine all
all_tests = ep01 + ep02 + ep03

# Write checkpoint
checkpoint = {
    "batch": 1,
    "completed_endpoints": ["EP_01", "EP_02", "EP_03"],
    "total_so_far": len(all_tests),
    "cases": all_tests
}

checkpoint_path = f"{session_dir}/checkpoint_batch_1.json"
with open(checkpoint_path, "w", encoding="utf-8") as f:
    json.dump(checkpoint, f, ensure_ascii=False)

print(f"Checkpoint written: {checkpoint_path}")
print(f"  EP_01: {len(ep01)} tests (TC_US4_001-{ep01[-1][0].split('_')[-1]})")
print(f"  EP_02: {len(ep02)} tests (renumbered, offset +{offset})")
print(f"  EP_03: {len(ep03)} tests")
print(f"  Total Batch 1: {len(all_tests)} test cases")
