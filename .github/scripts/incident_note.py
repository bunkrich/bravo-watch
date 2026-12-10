#!/usr/bin/env python3
"""Read an incident note (.github/incidents/<fingerprint>.md) written by the incident-responder routine.

The note starts with a front block of `key: value` lines between two `---` lines (format in docs/routines/incident.md).
The Incident PR workflow uses this to title the draft PR and to post the #alerts card. It never fails: a missing or broken
note gives defaults that say so, so Brent still gets an alert.

Usage:
  python3 .github/scripts/incident_note.py --file .github/incidents/abc123.md --jsonl row.jsonl   # writes one JSON line
  python3 .github/scripts/incident_note.py --file ... --get title                                # prints one value
"""
import argparse, json, sys

DEFAULTS = {
    "title": "Incident (note missing or unreadable)",
    "severity": "yellow",
    "outcome": "partial",
    "fix": "no",
    "needs_brent": "Open the branch: the routine's note could not be read",
    "summary": "",
    "times_seen": "1",
}
SEVERITY = {"red": "🔴", "yellow": "🟡", "white": "⚪"}


def parse(text):
    """Note text -> dict of front-block values, defaults filled in, severity/outcome/fix cleaned."""
    note = dict(DEFAULTS)
    lines = (text or "").splitlines()
    if lines and lines[0].strip() == "---":
        for line in lines[1:]:
            if line.strip() == "---":
                break
            key, sep, value = line.partition(":")
            if sep and key.strip():
                note[key.strip().lower()] = value.strip()
    note["severity"] = note["severity"].lower() if note["severity"].lower() in SEVERITY else "yellow"
    note["outcome"] = note["outcome"].lower() if note["outcome"].lower() in ("ok", "partial", "failed") else "partial"
    note["fix"] = "yes" if note["fix"].lower() in ("yes", "true", "y") else "no"
    note["severity_label"] = SEVERITY[note["severity"]] + " " + note["severity"]
    # Discord card colour: red incidents show as failed, the rest as partial. Every incident needs Brent's approval.
    note["card_status"] = "failed" if note["severity"] == "red" else "partial"
    if not note.get("needs_brent"):
        note["needs_brent"] = "Review and approve the draft PR" if note["fix"] == "yes" else "No fix proposed: decide what to do"
    return note


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--file", required=True)
    ap.add_argument("--jsonl")
    ap.add_argument("--get")
    a = ap.parse_args(argv)
    try:
        with open(a.file, encoding="utf-8") as f:
            note = parse(f.read())
    except OSError:
        note = parse("")
    if a.jsonl:
        with open(a.jsonl, "w", encoding="utf-8") as f:
            f.write(json.dumps(note, ensure_ascii=False) + "\n")
    if a.get:
        print(note.get(a.get.lower(), ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
