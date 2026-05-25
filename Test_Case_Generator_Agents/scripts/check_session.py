#!/usr/bin/env python3
"""
Runs on every Claude Stop event.
Prints a reminder if a test-generation session is in progress (status != completed).
"""
import json
import os
from pathlib import Path


def main():
    output = Path("output")
    if not output.exists():
        return

    for session_dir in sorted(output.iterdir(), reverse=True):
        sfile = session_dir / "session.json"
        if not sfile.exists():
            continue
        try:
            with open(sfile) as f:
                s = json.load(f)
        except Exception:
            continue

        if s.get("status") == "collecting_inputs":
            print(f"\n💬 Session {s['session_id']} is waiting for input.")
            return
        if s.get("status") == "in_progress":
            print(f"\n⏳ Session {s['session_id']} pipeline is running...")
            return
        if s.get("status") == "completed":
            # Find the Excel file
            for xlsx in session_dir.glob("*.xlsx"):
                size = os.path.getsize(xlsx) // 1024
                print(f"\n📊 Latest report: {xlsx}  ({size} KB)")
            return


if __name__ == "__main__":
    main()
