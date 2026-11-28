"""relay turn <role>: owner override of whose turn it is (for example after a planner swap)."""
from .state import get, set_field
from .textio import read, write


def run(root, role):
    path = root / ".agents" / "STATE.md"
    state = read(path)
    old = get(state, "turn")
    write(path, set_field(state, "turn", role))
    print(f"turn: {old} -> {role}")
    return 0
