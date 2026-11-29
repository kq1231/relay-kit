"""relay init: drop .agents/ and the AGENTS.md section into a project. Safe to run twice."""
import shutil

from . import VERSION
from .paths import TEMPLATES
from .state import set_field
from .textio import read, write

SECTION_HEADING = "## Multi-agent workflow (relay)"


def _put(src, dest, overwrite, log):
    if dest.exists() and not overwrite:
        log.append(f"kept     {dest.name}")
        return
    shutil.copyfile(src, dest)
    log.append(f"written  {dest.parent.name}/{dest.name}")


def _agents_md(root, log, refresh):
    path = root / "AGENTS.md"
    section = read(TEMPLATES / "agents_md_section.md")
    if not path.exists():
        write(path, "# AGENTS.md\n\n" + section)
        log.append("created  AGENTS.md (with the relay section)")
        return
    text = read(path)
    if SECTION_HEADING in text:
        if refresh:
            # Replace the existing relay section (heading up to the next "## "
            # heading) so a kit upgrade refreshes the activation rules without
            # touching the project's own rules.
            lines = text.split("\n")
            start = next(i for i, ln in enumerate(lines) if ln.strip() == SECTION_HEADING)
            end = len(lines)
            for i in range(start + 1, len(lines)):
                if lines[i].startswith("## "):
                    end = i
                    break
            text = "\n".join(lines[:start] + section.rstrip("\n").split("\n") + [""] + lines[end:])
            write(path, text)
            log.append("updated  AGENTS.md (relay section refreshed)")
        else:
            log.append("kept     AGENTS.md (relay section already there; use init --refresh to update it)")
        return
    write(path, text.rstrip("\n") + "\n\n" + section)
    log.append("updated  AGENTS.md (relay section added at the end)")


def run(root, goal, refresh):
    ag = root / ".agents"
    for d in ("inbox", "messages", "archive", "scratch", "templates"):
        (ag / d).mkdir(parents=True, exist_ok=True)
    log = []
    _put(TEMPLATES / "agents" / "README.md", ag / "README.md", refresh, log)
    _put(TEMPLATES / "agents" / "STATE.md", ag / "STATE.md", False, log)
    _put(TEMPLATES / "agents" / "decisions.md", ag / "decisions.md", False, log)
    for f in sorted((TEMPLATES / "messages").glob("*.md")):
        _put(f, ag / "templates" / f.name, refresh, log)
    for d in ("inbox", "messages"):
        keep = ag / d / ".gitkeep"
        if not keep.exists():
            write(keep, "")
    if not (ag / ".gitignore").exists():
        write(ag / ".gitignore", "scratch/\n")
    write(ag / ".relay-version", VERSION + "\n")
    if goal:
        write(ag / "STATE.md", set_field(read(ag / "STATE.md"), "goal", goal))
    _agents_md(root, log, refresh)
    for line in log:
        print(line)
    print("\nDone. Next: relay status, then relay resume <role>")
    return 0
