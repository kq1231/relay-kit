"""Parsing and checking message headers. A header is 'key: value' lines between two '---' lines."""
import re

TYPES = ("PLAN", "TASK", "REPORT", "QUESTION", "ANSWER", "DECISION", "HANDOFF", "VERIFY")
STAGES = ("planning", "delegated", "executing", "verifying", "closed")
REQUIRED = ("type", "from", "to", "next_turn")
NAME = re.compile(r"^[a-z0-9][a-z0-9-]*$")


def split(text):
    """Return (header dict, header lines, body lines). Raise ValueError if malformed."""
    lines = text.lstrip("\ufeff\r\n ").split("\n")
    if lines[0].strip() != "---":
        raise ValueError("message must start with a '---' header line")
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            hdr = {}
            for ln in lines[1:i]:
                if ":" in ln:
                    k, v = ln.split(":", 1)
                    hdr[k.strip()] = v.strip()
            return hdr, lines[1:i], lines[i + 1:]
    raise ValueError("header is not closed by a second '---' line")


def validate(hdr):
    errors = [f"missing '{k}'" for k in REQUIRED if not hdr.get(k)]
    if hdr.get("type") and hdr["type"] not in TYPES:
        errors.append(f"unknown type '{hdr['type']}'")
    for k in ("from", "to", "next_turn"):
        v = hdr.get(k, "")
        if v and not NAME.match(v):
            errors.append(f"'{k}: {v}' is not a valid name (lowercase letters, digits, dashes; fill in template placeholders)")
    if hdr.get("stage") and hdr["stage"] not in STAGES:
        errors.append(f"unknown stage '{hdr['stage']}' (use one of: {', '.join(STAGES)})")
    return errors


def render(hdr_lines, body_lines, mid):
    """Message text with the id line added right after the opening '---'."""
    kept = [ln for ln in hdr_lines if not ln.strip().startswith("id:")]
    return "\n".join(["---", f"id: {mid}", *kept, "---", *body_lines])


def slug_of(stem, mtype):
    s = stem
    if s.upper() == mtype:
        s = ""
    elif s.upper().startswith(mtype + "-"):
        s = s[len(mtype) + 1:]
    s = re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")
    return s[:40] or "msg"
