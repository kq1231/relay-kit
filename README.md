# relay-kit

A tiny toolkit for running several LLMs on one project: planners plan and
audit, an executor codes. The loop is plan -> execute -> audit -> help ->
close; reviews happen only when Abu asks. Models talk through files, and Abu
relays with as few clicks as possible.

Read `PROTOCOL.md` for the rules. Templates live in `templates/`.

## Status
- Stage 1: protocol, layout, templates (this folder)
- Stage 2: `relay.py` (init, sort, close, turn, resume, status, scope, prune) - built, sandbox-tested
- Stage 3: `PLAYBOOK.md` (edge cases), `relay scope`, secret check in `relay sort` - built, under test
- Stage 4: pilot on lecture-notes-engine - not started

## Commands (run inside any project folder)
    relay init                  add .agents/ and the AGENTS.md section
    relay sort                  number the messages waiting in .agents/inbox/
    relay resume <role>         print + copy a paste-ready resume prompt
    relay status                goal, stage, whose turn, what is waiting
        relay close <slug>          archive finished work (messages are moved, not deleted)
        relay turn <role>           owner override of whose turn it is
            relay scope [id]            files changed outside the TASK's scope (needs git)
        relay prune --older-than 90d   owner only: delete old archive, asks first
