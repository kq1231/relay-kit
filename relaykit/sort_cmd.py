"""relay sort: number the messages waiting in .agents/inbox/ and update STATE.md."""
from . import decisions, messages, secretscan
from .state import get, set_field, set_section
from .textio import read, write


def run(root):
    ag = root / ".agents"
    inbox, msgs = ag / "inbox", ag / "messages"
    files = sorted(inbox.glob("*.md"), key=lambda p: (p.stat().st_mtime, p.name))
    if not files:
        print("Inbox is empty.")
        return 0
    state_path = ag / "STATE.md"
    state = read(state_path)
    bad = 0
    for f in files:
        text = read(f)
        hits = secretscan.find(text)
        if hits:
            # The owner's call: a message that looks secret-shaped is still sorted.
            # Warn loudly, never refuse. Reference (not value) matters: names are fine in messages.
            print(f"WARNING {f.name}: looks like it contains a secret ({', '.join(hits)}). "
                  "Sorted anyway. If a real value leaked, tell the owner to rotate it.")
        try:
            hdr, hdr_lines, body = messages.split(text)
        except ValueError as e:
            print(f"SKIPPED {f.name}: {e}")
            bad += 1
            continue
        errors = messages.validate(hdr)
        if errors:
            print(f"SKIPPED {f.name}: " + "; ".join(errors))
            bad += 1
            continue
        mid = f"{int(get(state, 'next_msg') or 1):04d}"
        slug = messages.slug_of(f.stem, hdr["type"])
        dest = msgs / f"{mid}-{hdr['type']}-{slug}.md"
        write(dest, messages.render(hdr_lines, body, mid))
        f.unlink()
        state = set_field(state, "turn", hdr["next_turn"])
        state = set_field(state, "next_msg", f"{int(mid) + 1:04d}")
        state = set_section(state, "Next step", f"{hdr['next_turn']}: act on {dest.name} ({hdr['type']} from {hdr['from']}).")
        if hdr.get("stage"):
            state = set_field(state, "stage", hdr["stage"])
            if hdr.get("open"):
                state = set_section(state, "Open items", f"- {hdr['open']}")
        if hdr["type"] == "DECISION":
            decisions.append_line(ag / "decisions.md", mid, body)
        write(state_path, state)
        print(f"{f.name} -> {dest.name}   turn: {hdr['next_turn']}")
    if bad:
        print(f"{bad} file(s) skipped and still in inbox. Write a corrected new file, then delete the bad one.")
    return 1 if bad else 0
