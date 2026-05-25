#!/usr/bin/env python3
"""
Output folder cleanup utility.
Only runs when the user explicitly invokes /clear-api-tests or
when the orchestrator calls it with --session.

Usage:
  python scripts/cleanup_output.py --all
  python scripts/cleanup_output.py --session output/session_YYYYMMDD_HHMMSS
"""
import os
import sys
import shutil
from pathlib import Path


def clear_all(output_dir="output"):
    root = Path(output_dir)
    if not root.exists():
        print(f"Nothing to clear — {output_dir}/ does not exist.")
        return

    removed = 0
    for item in root.iterdir():
        if item.name == ".gitkeep":
            continue
        if item.is_dir():
            shutil.rmtree(item)
            print(f"  Removed dir:  {item}")
        else:
            item.unlink()
            print(f"  Removed file: {item}")
        removed += 1

    if removed == 0:
        print("Output folder is already empty.")
    else:
        print(f"\nCleared {removed} item(s) from {output_dir}/")


def clear_session(session_path: str):
    path = Path(session_path)
    if not path.exists():
        print(f"Session not found: {session_path}")
        sys.exit(1)
    if not path.is_dir():
        print(f"Not a directory: {session_path}")
        sys.exit(1)

    shutil.rmtree(path)
    print(f"Session cleared: {session_path}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: cleanup_output.py --all  OR  cleanup_output.py --session <path>")
        sys.exit(1)

    mode = sys.argv[1]

    if mode == "--all":
        clear_all()
    elif mode == "--session":
        if len(sys.argv) < 3:
            print("Error: --session requires a path argument")
            print("  Example: cleanup_output.py --session output/session_20260507_120000")
            sys.exit(1)
        clear_session(sys.argv[2])
    else:
        print(f"Unknown mode: {mode}")
        print("Usage: cleanup_output.py --all  OR  cleanup_output.py --session <path>")
        sys.exit(1)
