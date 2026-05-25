# Senior IT Instructor — Agent

## Folder Structure

```
Instructor/
├── instructor-agent.md     ← Agent definition (source of truth)
├── README.md               ← This file
├── sessions/               ← Session state files (auto-managed)
│   ├── current_session.json        ← Active session
│   └── session_<id>_complete.json  ← Archived completed sessions
└── output/                 ← Generated reports
    ├── report_<session_id>.md
    ├── report_<session_id>.html
    ├── report_<session_id>.docx
    └── generate_report.py          ← Auto-generated for .docx builds
```

## How to Invoke

In Claude Code, type:

```
/agent senior-it-instructor
```

Or reference the agent directly in any prompt by mentioning the topics you want to learn.

## What It Does

1. **Session check** — detects prior work, offers resume or fresh start
2. **Requirement gathering** — audience, depth, language, output format
3. **Duplicate merging** — finds overlapping topics in your document and merges them
4. **Batch processing** — splits large documents (>8 topics) into manageable batches
5. **Deep-dive explanations** — confusion points, analogies, real code, production usage
6. **Output generation** — `.docx`, `.md`, `.html`, `.pdf`, or console

## Dropping Input Files

Place any input `.txt`, `.md`, or `.pdf` files in this `Instructor/` folder and give the agent the path, e.g.:

```
Instructor/my_topics.txt
```
