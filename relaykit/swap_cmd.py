"""relay swap <planner>: one step to bring in another planner (roster + turn + resume prompt)."""
from . import resume_cmd, roles, roster_cmd, turn_cmd
from .state import get
from .textio import read

CHAT_PLANNERS = ("sonnet", "deepseek")


def run(root, new, max_chars):
    state = read(root / ".agents" / "STATE.md")
    current = [n.strip() for n in get(state, "roster").split(",") if n.strip()]
    current = [n for n in current if roles.mode_of(n) is not None]
    kept = [n for n in current if n not in CHAT_PLANNERS or n == new]
    if new not in kept:
        kept.insert(0, new)
    if not any(roles.kind_of(n) == "executor" for n in kept):
        kept.append("glm-executor")
    code = roster_cmd.run(root, kept)
    if code:
        return code
    turn_cmd.run(root, new)
    return resume_cmd.run(root, new, max_chars, False)
