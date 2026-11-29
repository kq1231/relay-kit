"""relay resume <role>: build and copy a paste-ready prompt so a model can continue without re-explaining."""
from . import clipboard, prompt_text, roles
from .paths import KIT, TEMPLATES, fwd
from .state import get
from .textio import read, write

AGENTS_MD_CAP = 12000
TEMPLATES_FOR = {
    "planner": ["PLAN", "TASK", "ANSWER", "DECISION", "HANDOFF", "QUESTION"],
    "executor": ["REPORT", "QUESTION"],
    "reviewer": ["REVIEW", "QUESTION"],
}


def _fill(text, root, role, kind):
    roster = get(read(root / ".agents" / "STATE.md"), "roster") or "not set (ask the owner)"
    pairs = {
        "{KIF}": "@" + "Kif", "{OPEN}": "`" * 4 + "kifdiff", "{CLOSE}": "`" * 4,
        "{ROOT}": fwd(root), "{KIT}": fwd(KIT), "{ROLE}": role, "{KIND}": kind,
        "{KIND_TEXT}": prompt_text.KIND_TEXT[kind], "{ROSTER}": roster,
    }
    for k, v in pairs.items():
        text = text.replace(k, v)
    return text


def _template(ag, name):
    p = ag / "templates" / f"{name}.md"
    return read(p if p.exists() else TEMPLATES / "messages" / f"{name}.md")


def _tail(path, n):
    if not path.exists():
        return ""
    rows = [ln for ln in read(path).splitlines() if ln.strip() and not ln.startswith("#") and not ln.startswith("format:")]
    return "\n".join(rows[-n:])


def _pack_messages(files, budget):
    """Newest messages first, whole or not at all. Returns (text, omitted names)."""
    kept, used = [], 0
    for f in reversed(files):
        block = f"### {f.name}\n{read(f)}\n"
        if used + len(block) > budget:
            break
        kept.append(block)
        used += len(block)
    omitted = [f.name for f in files[: len(files) - len(kept)]]
    if not kept and files and budget > 500:
        text = read(files[-1])[:budget - 200]
        kept = [f"### {files[-1].name} (cut to fit)\n{text}\n"]
        omitted = [f.name for f in files[:-1]]
    return "\n".join(reversed(kept)), omitted


def build_web(root, role, max_chars):
    ag = root / ".agents"
    kind = roles.kind_of(role)
    notes = []
    head = [_fill(prompt_text.INTRO, root, role, kind),
            _fill(read(TEMPLATES / "kifdiff_cheatsheet.md"), root, role, kind),
            _fill(prompt_text.DELIVERY, root, role, kind)]
    tpl = "\n".join(f"### {n}\n```\n{_template(ag, n)}\n```\n" for n in TEMPLATES_FOR[kind])
    head.append("## Message templates\n" + tpl)

    agents_md = root / "AGENTS.md"
    if agents_md.exists():
        text = read(agents_md)
        if len(text) > AGENTS_MD_CAP:
            text = text[:AGENTS_MD_CAP] + f"\n[... AGENTS.md cut at {AGENTS_MD_CAP} chars. READ it for the rest ...]"
            notes.append("AGENTS.md was cut to fit.")
        head.append("## Project rules (AGENTS.md, wins on any conflict about how to work here)\n" + text)
    head.append("## .agents/README.md\n" + read(ag / "README.md"))
    state = read(ag / "STATE.md")
    head.append("## STATE.md (current)\n" + state)
    dec = _tail(ag / "decisions.md", 10)
    if dec:
        head.append("## Recent decisions\n" + dec)
    idx = _tail(ag / "archive" / "INDEX.md", 5)
    if idx:
        head.append("## Archived work (not included here; READ the folder if needed)\n" + idx)

    final = _fill(prompt_text.FINAL, root, role, kind)
    used = sum(len(h) for h in head) + len(final) + 200
    budget = max(0, max_chars - used)
    if used > max_chars:
        notes.append(f"Fixed parts alone are {used} chars, over the limit of {max_chars}. No messages were included.")
    files = sorted((ag / "messages").glob("*.md"))
    body, omitted = _pack_messages(files, budget) if budget else ("", [f.name for f in files])
    head.append("## Active messages (oldest first)\n" + (body or "(none)"))
    if omitted:
        names = ", ".join(omitted)
        head.append(f"Not included to save space (READ from {fwd(ag)}/messages/ if needed): {names}")
        notes.append(f"{len(omitted)} older message(s) left out.")
    head.append(final)
    return "\n\n".join(head) + "\n", notes


def run(root, role, max_chars, show):
    mode = roles.mode_of(role)
    if mode is None:
        print(f"Unknown model family '{roles.family(role)}'. Add one line to MODELS in relaykit/roles.py ('web' or 'file').")
        return 1
    notes = []
    state = read(root / ".agents" / "STATE.md")
    if get(state, "turn") != role:
        notes.append(f"STATE says turn is '{get(state, 'turn')}', not '{role}'. To hand the turn over: relay turn {role}")
    roster = [n.strip() for n in get(state, "roster").split(",") if n.strip()]
    if role not in roster:
        notes.append(f"'{role}' is not on the roster ({', '.join(roster) or 'not set'}). Add it first: relay roster <names including {role}>")
    if mode == "file":
        text = f"Read .agents/README.md and continue as {role}."
    else:
        text, more = build_web(root, role, max_chars)
        notes += more
    out = root / ".agents" / "scratch" / f"resume-{role}.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    write(out, text)
    copied = clipboard.copy(text)
    print(f"Resume prompt for {role}: {len(text)} chars (about {len(text) // 4} tokens), mode={mode}")
    print("Copied to the clipboard." if copied else "Could not copy. Open the saved file and copy it by hand.")
    print(f"Saved: {out}")
    for n in notes:
        print("NOTE: " + n)
    if show or mode == "file":
        print("\n" + text)
    return 0
