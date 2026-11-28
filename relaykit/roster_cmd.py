"""relay roster [names...]: show or set which models are active this session."""
import re

from . import roles
from .messages import NAME
from .state import get
from .textio import read, write


def run(root, names):
    path = root / ".agents" / "STATE.md"
    state = read(path)
    if not names:
        print("roster: " + (get(state, "roster") or "(not set)"))
        return 0
    bad = [n for n in names if not NAME.match(n) or roles.mode_of(n) is None]
    if bad:
        print("Unknown model name(s): " + ", ".join(bad)
              + ". Use names like sonnet, deepseek, glm-planner, glm-executor (families are listed in relaykit/roles.py).")
        return 1
    line = "roster: " + ", ".join(names)
    if re.search(r"^roster:.*$", state, re.M):
        state = re.sub(r"^roster:.*$", lambda m: line, state, count=1, flags=re.M)
    else:
        state = re.sub(r"^(turn:.*)$", lambda m: m.group(1) + "\n" + line, state, count=1, flags=re.M)
    write(path, state)
    print(line)
    return 0
