"""relay status: where are we, whose turn, what is waiting."""
from . import VERSION
from .state import get, get_section
from .textio import read


def run(root):
    ag = root / ".agents"
    state = read(ag / "STATE.md")
    print(f"project : {root}")
    print(f"goal    : {get(state, 'goal')}")
    print(f"stage   : {get(state, 'stage')}")
    print(f"turn    : {get(state, 'turn')}")
    print(f"roster  : {get(state, 'roster') or '(not set: relay roster <names>)'}")
    print(f"next_msg: {get(state, 'next_msg')}")
    print("\nNext step:\n  " + get_section(state, "Next step").replace("\n", "\n  "))
    waiting = sorted((ag / "inbox").glob("*.md"))
    if waiting:
        print(f"\nWARNING: {len(waiting)} message(s) waiting in inbox. Run: relay sort")
    msgs = sorted((ag / "messages").glob("*.md"))
    print(f"\nActive messages: {len(msgs)} (newest 5)")
    for m in msgs[-5:]:
        print("  " + m.name)
    index = ag / "archive" / "INDEX.md"
    if index.exists():
        rows = [ln for ln in read(index).splitlines() if ln.strip() and not ln.startswith("#") and not ln.startswith("format:")]
        if rows:
            print("\nArchive (latest 10):")
            for ln in rows[-10:]:
                print("  " + ln)
    ver_file = ag / ".relay-version"
    have = read(ver_file).strip() if ver_file.exists() else "unknown"
    if have != VERSION:
        print(f"\nWARNING: this project has rules v{have}, the kit is v{VERSION}. Run: relay init --refresh")
    return 0
