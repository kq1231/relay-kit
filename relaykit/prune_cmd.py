"""relay prune: the only way archived work is ever deleted. Owner only, asks first."""
import datetime
import re
import shutil
import sys


def run(root, older_than):
    m = re.fullmatch(r"(\d+)d", older_than)
    if not m:
        print("Use --older-than <N>d, for example 90d.")
        return 2
    if not sys.stdin.isatty():
        print("prune asks for confirmation and needs a real terminal. Run it yourself, not through an LLM or KifDiff.")
        return 1
    cutoff = datetime.date.today() - datetime.timedelta(days=int(m.group(1)))
    old = []
    archive = root / ".agents" / "archive"
    for d in sorted(archive.iterdir()) if archive.is_dir() else []:
        if not d.is_dir():
            continue
        try:
            day = datetime.date.fromisoformat(d.name[:10])
        except ValueError:
            continue
        if day < cutoff:
            old.append(d)
    if not old:
        print("Nothing older than that.")
        return 0
    print("Would delete:")
    for d in old:
        print("  " + d.name)
    if input("Delete these folders? [y/N] ").strip().lower() != "y":
        print("Cancelled.")
        return 0
    for d in old:
        shutil.rmtree(d)
    print(f"Deleted {len(old)} folder(s). INDEX.md lines are kept.")
    return 0
