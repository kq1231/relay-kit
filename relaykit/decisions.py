"""Adds one line to decisions.md whenever a DECISION message is sorted."""
import datetime

from .textio import read, write


def _first_under(body_lines, heading):
    want = f"## {heading}".lower()
    for i, ln in enumerate(body_lines):
        if ln.strip().lower() == want:
            for nxt in body_lines[i + 1:]:
                if nxt.strip().startswith("##"):
                    return ""
                if nxt.strip():
                    return nxt.strip().lstrip("- ").replace("|", "/")
    return ""


def append_line(path, mid, body_lines):
    decided = _first_under(body_lines, "Decided") or "(see message)"
    agreed = _first_under(body_lines, "Agreed by") or "unknown"
    line = f"{datetime.date.today().isoformat()} | {mid} | {decided} | {agreed}\n"
    try:
        old = read(path)
    except FileNotFoundError:
        old = "# Decisions\n"
    write(path, old.rstrip("\n") + "\n" + line)
