---
name: clear-api-tests
description: >
  Clear all generated test output files from the output/ folder, or clear a single session.
  Use when the user says "/clear-api-tests", "clear test output", "delete generated tests",
  "wipe the output folder", or "clear session <name>".
---

# Skill: clear-api-tests

Clear generated test output from the output/ folder.

## Detect scope from user message

- If the user mentions a specific session ID (e.g. "clear session_20260507_223427") → clear that session only.
- Otherwise → offer to clear all sessions.

---

## Clear a specific session

1. Confirm with the user:
```
⚠️  CLEAR SESSION: output/<session_id>/
This will permanently delete all files in that session folder
(Excel report, JSON files, etc.).

Type YES to confirm, or anything else to cancel:
```

2. If confirmed:
```bash
python scripts/cleanup_output.py --session output/<session_id>
```

3. Report:
```
✅ Session output/<session_id>/ has been deleted.
```

---

## Clear all sessions

1. Run `ls output/` to list existing sessions (skip `.gitkeep`).

2. If output/ is already empty:
```
✅ Output folder is already empty — nothing to clear.
```

3. If sessions exist, show the list and confirm:
```
⚠️  CLEAR ALL OUTPUT
This will permanently delete ALL sessions in output/:
   • session_YYYYMMDD_HHMMSS  (Excel: yes/no, N test cases)
   • ...

Type YES to confirm, or anything else to cancel:
```

4. If confirmed with "YES" (case-insensitive):
```bash
python scripts/cleanup_output.py --all
```

5. Report:
```
✅ Output folder cleared. Ready for the next test generation session.
```

6. If not confirmed:
```
❌ Cancelled. Your output files are safe.
```
