import json
import re
import os
from datetime import datetime

session_dir = "output/session_20260508_120000"
tool_results_dir = r"C:\Users\AnuragPandey3\.claude\projects\C--Users-AnuragPandey3-Documents-Test-Case-Generator\6ed8ad81-4200-42d4-b5f6-b3f940da7643\tool-results"


def load_from_temp(filename):
    with open(f"{session_dir}/{filename}", "r", encoding="utf-8") as f:
        return json.load(f)


def load_from_tool_result(tool_id):
    path = os.path.join(tool_results_dir, f"{tool_id}.json")
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    return json.loads(data[0]["text"])


def renumber_tc(tc_id, offset):
    match = re.match(r"(TC_US\d+_)(\d+)$", tc_id)
    if match:
        prefix = match.group(1)
        num = int(match.group(2))
        return f"{prefix}{num + offset:03d}"
    return tc_id


def apply_offset(tests, offset):
    for tc in tests:
        tc[0] = renumber_tc(tc[0], offset)
    return tests


# ── Load all endpoints ──────────────────────────────────────────────────────

print("Loading EP_01 (temp_ep01.json)...")
ep01 = load_from_temp("temp_ep01.json")
print(f"  EP_01: {len(ep01)} tests ({ep01[0][0]} to {ep01[-1][0]})")

print("Loading EP_02 (tool result: toolu_bdrk_01AK579hvamJCxQGKsYAHhHH)...")
ep02 = load_from_tool_result("toolu_bdrk_01AK579hvamJCxQGKsYAHhHH")
print(f"  EP_02 raw: {len(ep02)} tests ({ep02[0][0]} to {ep02[-1][0]})")

print("Loading EP_03 (temp_ep03.json)...")
ep03 = load_from_temp("temp_ep03.json")
print(f"  EP_03: {len(ep03)} tests ({ep03[0][0]} to {ep03[-1][0]})")

print("Loading EP_04 (tool result: toolu_bdrk_01JepznudKpLPYennu39tomU)...")
ep04 = load_from_tool_result("toolu_bdrk_01JepznudKpLPYennu39tomU")
print(f"  EP_04: {len(ep04)} tests ({ep04[0][0]} to {ep04[-1][0]})")

print("Loading EP_05 (tool result: toolu_bdrk_01EY2zpGw6kx1wHLh5hxKH4i)...")
ep05 = load_from_tool_result("toolu_bdrk_01EY2zpGw6kx1wHLh5hxKH4i")
print(f"  EP_05: {len(ep05)} tests ({ep05[0][0]} to {ep05[-1][0]})")

print("Loading EP_06 (tool result: toolu_bdrk_01LszWtdujGX4hcZt2oFQLAe)...")
ep06 = load_from_tool_result("toolu_bdrk_01LszWtdujGX4hcZt2oFQLAe")
print(f"  EP_06 raw: {len(ep06)} tests ({ep06[0][0]} to {ep06[-1][0]})")

# ── Renumber EP_02 ──────────────────────────────────────────────────────────
# EP_01 ends at 034; EP_02 raw starts at 031 to offset = 034 - 031 + 1 = 4
ep01_last = int(ep01[-1][0].split("_")[-1])
ep02_start = int(ep02[0][0].split("_")[-1])
ep02_offset = ep01_last - ep02_start + 1
print(f"\nRenumbering EP_02: offset +{ep02_offset} ({ep02[0][0]} to TC_US4_{ep02_start + ep02_offset:03d})")
ep02 = apply_offset(ep02, ep02_offset)
print(f"  EP_02 renumbered: {ep02[0][0]} to {ep02[-1][0]}")

# ── Renumber EP_06 ──────────────────────────────────────────────────────────
# EP_05 ends at 056; EP_06 raw starts at 041 to offset = 056 - 041 + 1 = 16
ep05_last = int(ep05[-1][0].split("_")[-1])
ep06_start = int(ep06[0][0].split("_")[-1])
ep06_offset = ep05_last - ep06_start + 1
print(f"\nRenumbering EP_06: offset +{ep06_offset} ({ep06[0][0]} to TC_US6_{ep06_start + ep06_offset:03d})")
ep06 = apply_offset(ep06, ep06_offset)
print(f"  EP_06 renumbered: {ep06[0][0]} to {ep06[-1][0]}")

# ── Write checkpoints ───────────────────────────────────────────────────────
batch1 = ep01 + ep02 + ep03
checkpoint1 = {
    "batch": 1,
    "completed_endpoints": ["EP_01", "EP_02", "EP_03"],
    "total_so_far": len(batch1),
    "cases": batch1
}
with open(f"{session_dir}/checkpoint_batch_1.json", "w", encoding="utf-8") as f:
    json.dump(checkpoint1, f, ensure_ascii=False)
print(f"\n[OK] Batch 1 checkpoint: {len(batch1)} tests")
print(f"  EP_01: {len(ep01)} | EP_02: {len(ep02)} | EP_03: {len(ep03)}")

all_tests = batch1 + ep04 + ep05 + ep06
checkpoint2 = {
    "batch": 2,
    "completed_endpoints": ["EP_01", "EP_02", "EP_03", "EP_04", "EP_05", "EP_06"],
    "total_so_far": len(all_tests),
    "cases": all_tests
}
with open(f"{session_dir}/checkpoint_batch_2.json", "w", encoding="utf-8") as f:
    json.dump(checkpoint2, f, ensure_ascii=False)
print(f"\n[OK] Batch 2 checkpoint: {len(all_tests)} tests total")
print(f"  EP_04: {len(ep04)} | EP_05: {len(ep05)} | EP_06: {len(ep06)}")

# ── Count technique distribution ────────────────────────────────────────────
technique_counts = {}
user_stories_set = set()
for tc in all_tests:
    tech = tc[9] if len(tc) > 9 else "Unknown"
    technique_counts[tech] = technique_counts.get(tech, 0) + 1
    us = tc[1] if len(tc) > 1 else ""
    if us:
        user_stories_set.add(us)

# ── Write test_cases.json ────────────────────────────────────────────────────
test_cases_json = {
    "session_id": "session_20260508_120000",
    "generated_at": datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ"),
    "testing_tool": "RestAssured (Java) + TestNG + Postman + BDD Cucumber",
    "total_count": len(all_tests),
    "technique_counts": {
        "Positive": technique_counts.get("Positive", 0),
        "Negative": technique_counts.get("Negative", 0),
        "BVA": technique_counts.get("BVA", 0),
        "EP": technique_counts.get("EP", 0),
        "Decision Table": technique_counts.get("Decision Table", 0),
        "State Transition": technique_counts.get("State Transition", 0),
        "Security": technique_counts.get("Security", 0),
        "Edge Case": technique_counts.get("Edge Case", 0),
    },
    "user_stories": sorted(list(user_stories_set)),
    "test_cases": all_tests
}
with open(f"{session_dir}/test_cases.json", "w", encoding="utf-8") as f:
    json.dump(test_cases_json, f, ensure_ascii=False)

print(f"\n[OK] test_cases.json written: {len(all_tests)} total test cases")
print("\nTechnique distribution:")
for tech, count in sorted(technique_counts.items()):
    print(f"  {tech:<20}: {count}")
print(f"\n  Other/unmatched: {sum(v for k,v in technique_counts.items() if k not in ['Positive','Negative','BVA','EP','Decision Table','State Transition','Security','Edge Case'])}")
