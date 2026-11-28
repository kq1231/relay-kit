"""relay close: archive finished work. Moves messages, never deletes them."""
import datetime
import re
import shutil

from .state import get, set_field, set_section
from .textio import read, write


def _index(path, today, folder, count, goal):
    if not path.exists():
        write(path, "# Archive index\n\nformat: date | folder | messages | goal\n\n")
    write(path, read(path).rstrip("\n") + f"\n{today} | {folder} | {count} messages | {goal}\n")


def _clear_scratch(scratch):
    """Scratch holds only regenerable files (logs, test output), so clearing it is safe."""
    if not scratch.is_dir():
        return
    for p in scratch.iterdir():
        if p.name == ".gitkeep":
            continue
        if p.is_dir():
            shutil.rmtree(p)
        else:
            p.unlink()


def run(root, slug):
    ag = root / ".agents"
    state = read(ag / "STATE.md")
    stage = get(state, "stage")
    if stage in ("executing", "verifying"):
        print(f"Refusing: stage is '{stage}', so the work is not finished. "
              "Write a DECISION with 'stage: closed', run relay sort, then close.")
        return 1
    if list((ag / "inbox").glob("*.md")):
        print("Refusing: the inbox has unsorted messages. Run: relay sort")
        return 1
    files = sorted((ag / "messages").glob("*.md"))
    if not files:
        print("Nothing to archive.")
        return 0
    slug = re.sub(r"[^a-z0-9]+", "-", (slug or "work").lower()).strip("-") or "work"
    today = datetime.date.today().isoformat()
    dest = ag / "archive" / f"{today}-{slug}"
    n = 2
    while dest.exists():
        dest = ag / "archive" / f"{today}-{slug}-{n}"
        n += 1
    dest.mkdir(parents=True)
    for f in files:
        shutil.move(str(f), str(dest / f.name))
    _index(ag / "archive" / "INDEX.md", today, dest.name, len(files), get(state, "goal"))
    _clear_scratch(ag / "scratch")
    state = set_field(state, "stage", "closed")
    state = set_field(state, "turn", "abu")
    state = set_field(state, "goal", "(not set yet)")
    state = set_section(state, "Next step", "Work closed and archived. Owner: set a new goal and start the next piece of work.")
    state = set_section(state, "Open items", "- none")
    write(ag / "STATE.md", state)
    print(f"Archived {len(files)} message(s) to {dest.relative_to(root)}. STATE reset (turn: abu).")
    return 0
