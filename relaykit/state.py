"""Reading and editing STATE.md: 'key: value' lines on top, '## Section' blocks below."""
import re


def get(text, key):
    m = re.search(rf"^{key}:[ \t]*(.*)$", text, re.M)
    return m.group(1).strip() if m else ""


def set_field(text, key, value):
    pat = re.compile(rf"^{key}:.*$", re.M)
    if not pat.search(text):
        raise ValueError(f"STATE.md has no '{key}:' line")
    return pat.sub(lambda m: f"{key}: {value}", text, count=1)


def get_section(text, title):
    m = re.search(rf"^## {re.escape(title)}\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    return m.group(1).strip() if m else ""


def set_section(text, title, body):
    pat = re.compile(rf"(^## {re.escape(title)}\n)(.*?)(?=^## |\Z)", re.M | re.S)
    if not pat.search(text):
        return text.rstrip("\n") + f"\n\n## {title}\n{body}\n"
    out = pat.sub(lambda m: m.group(1) + body + "\n\n", text, count=1)
    return out.rstrip("\n") + "\n"
