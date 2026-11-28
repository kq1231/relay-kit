"""relay scope [id]: list files changed outside a TASK's 'may edit' paths. Read-only; needs git."""
import fnmatch
import subprocess

from .textio import read


def parse_task(text):
    """Return (may_edit, must_not_touch) path lists from a TASK's Scope section."""
    may, forbidden, mode = [], [], None
    for ln in text.splitlines():
        s = ln.strip()
        low = s.lower()
        if low.startswith("may edit"):
            mode = may
        elif low.startswith("must not touch"):
            mode = forbidden
        elif mode is not None and s.startswith("- "):
            item = s[2:].strip().strip("`").replace("\\", "/")
            if item.startswith("./"):
                item = item[2:]
            if item and "<" not in item:
                mode.append(item)
        elif mode is not None and s:
            mode = None
    return may, forbidden


def matches(path, pat):
    if pat.endswith("/"):
        return path.startswith(pat)
    return path == pat or path.startswith(pat + "/") or fnmatch.fnmatch(path, pat)


def _git(root, *args):
    r = subprocess.run(["git", *args], cwd=root, capture_output=True, text=True, encoding="utf-8")
    return r.returncode, r.stdout


def changed_files(root):
    """Changed paths relative to the project root, or None if git is unavailable."""
    try:
        code, prefix = _git(root, "rev-parse", "--show-prefix")
        if code != 0:
            return None
        code, out = _git(root, "status", "--porcelain", "-z", "-uall")
    except OSError:
        return None
    if code != 0:
        return None
    prefix = prefix.strip()
    entries, files, i = out.split("\0"), [], 0
    while i < len(entries):
        e = entries[i]
        i += 1
        if len(e) < 4:
            continue
        if e[0] in "RC" or e[1] in "RC":
            i += 1  # with -z the next entry is the old name of a rename or copy
        path = e[3:]
        files.append(path[len(prefix):] if path.startswith(prefix) else "../" + path)
    return files


def run(root, task_id):
    if task_id and not task_id.isdigit():
        print("Give the TASK number, for example: relay scope 0003")
        return 1
    tasks = sorted((root / ".agents" / "messages").glob("*-TASK-*.md"))
    if task_id:
        tasks = [t for t in tasks if t.name.startswith(f"{int(task_id):04d}-")]
    if not tasks:
        print("No TASK message found in .agents/messages/.")
        return 1
    task = tasks[-1]
    may, forbidden = parse_task(read(task))
    if not may:
        print(f"{task.name} has no usable 'may edit' list (empty or still placeholders). Cannot check scope.")
        return 1
    files = changed_files(root)
    if files is None:
        print("Cannot read git status (not a git repository, or git is missing). List the changed files by hand in the REPORT.")
        return 1
    inside, outside, banned = [], [], []
    for f in files:
        if f.startswith(".agents/"):
            continue
        if any(matches(f, p) for p in forbidden):
            banned.append(f)
        elif any(matches(f, p) for p in may):
            inside.append(f)
        else:
            outside.append(f)
    print(f"TASK: {task.name}")
    print("may edit: " + ", ".join(may))
    for title, items in (("changed inside scope", inside),
                         ("CHANGED OUTSIDE SCOPE", outside),
                         ("TOUCHED A MUST-NOT-TOUCH PATH", banned)):
        print(f"\n{title}: {len(items)}")
        for f in items:
            print("  " + f)
    if outside or banned:
        print("\nFAIL. Files that were already changed before the TASK started also show up here: "
              "compare with the 'git status' at the start of the REPORT.")
        return 1
    print("\nOK: every changed file is inside the TASK's scope.")
    return 0
