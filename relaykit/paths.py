"""Where the kit is, and where the current project is."""
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
TEMPLATES = KIT / "templates"


def find_root(start=None):
    """Nearest folder (this one or a parent) that contains an .agents/ folder."""
    here = Path(start or Path.cwd()).resolve()
    for d in (here, *here.parents):
        if (d / ".agents").is_dir():
            return d
    return None


def fwd(path):
    """Forward-slash form, safe to paste into a KifDiff cwd= argument."""
    return str(path).replace("\\", "/")
