"""Command-line entry: parse arguments and hand over to one small module per command."""
import argparse
import sys
from pathlib import Path

from . import close_cmd, init_cmd, prune_cmd, resume_cmd, roster_cmd, scope_cmd, sort_cmd, status_cmd, swap_cmd, turn_cmd
from .messages import NAME
from .paths import find_root


def _parser():
    p = argparse.ArgumentParser(prog="relay", description="Planner/executor workflow helper. Run inside a project folder.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("init", help="add .agents/ and the AGENTS.md section to this folder")
    s.add_argument("--goal", default="", help="one-sentence goal for STATE.md")
    s.add_argument("--refresh", action="store_true", help="overwrite rule files and templates with the kit's version")
    sub.add_parser("sort", help="number the messages waiting in .agents/inbox/")
    s = sub.add_parser("close", help="archive finished work")
    s.add_argument("slug", nargs="?", default="work")
    sub.add_parser("status", help="goal, stage, whose turn, what is waiting")
    s = sub.add_parser("roster", help="show or set the models active this session")
    s.add_argument("names", nargs="*", help="for example: sonnet glm-planner glm-executor")
    s = sub.add_parser("swap", help="bring in another planner: roster + turn + resume prompt in one step")
    s.add_argument("role", help="for example: deepseek")
    s.add_argument("--max-chars", type=int, default=30000)
    s = sub.add_parser("scope", help="list files changed outside the TASK's may-edit paths (needs git)")
    s.add_argument("id", nargs="?", default="", help="TASK number; default is the newest TASK")
    s = sub.add_parser("turn", help="owner override: set whose turn it is")
    s.add_argument("role")
    s = sub.add_parser("resume", help="build and copy a resume prompt for a role")
    s.add_argument("role")
    s.add_argument("--max-chars", type=int, default=30000)
    s.add_argument("--print", dest="show", action="store_true", help="also print the prompt")
    s = sub.add_parser("prune", help="owner only: delete old archived work, asks first")
    s.add_argument("--older-than", required=True, help="for example 90d")
    return p


def main(argv):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    a = _parser().parse_args(argv)
    if a.cmd == "init":
        parent = find_root()
        here = Path.cwd().resolve()
        if parent and parent != here:
            print(f"An .agents/ folder already exists in a parent folder: {parent}. Run init there.")
            return 1
        return init_cmd.run(here, a.goal, a.refresh)
    root = find_root()
    if root is None:
        print("No .agents/ folder here or above. Run: relay init")
        return 1
    if a.cmd in ("turn", "resume", "swap") and not NAME.match(a.role):
        print(f"'{a.role}' is not a valid role name (lowercase letters, digits, dashes).")
        return 1
    if a.cmd == "sort":
        return sort_cmd.run(root)
    if a.cmd == "close":
        return close_cmd.run(root, a.slug)
    if a.cmd == "status":
        return status_cmd.run(root)
    if a.cmd == "scope":
        return scope_cmd.run(root, a.id)
    if a.cmd == "roster":
        return roster_cmd.run(root, a.names)
    if a.cmd == "swap":
        return swap_cmd.run(root, a.role, a.max_chars)
    if a.cmd == "turn":
        return turn_cmd.run(root, a.role)
    if a.cmd == "resume":
        return resume_cmd.run(root, a.role, a.max_chars, a.show)
    return prune_cmd.run(root, a.older_than)
