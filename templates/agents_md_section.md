## Multi-agent workflow (relay)

Several LLMs work on this repo. Coordination lives in `.agents/`.

- Start every session by reading `.agents/README.md`, then `.agents/STATE.md`.
- Act only when `turn:` in STATE.md is your role.
- Planners plan and write TASKs. The executor does TASKs inside scope and
  writes REPORTs. A different model verifies. The owner (Abu) decides.
- Write messages to `.agents/inbox/`, then run `relay sort`.
- Evidence rule: never claim a result you did not run. Paste command output.
- This AGENTS.md wins on any conflict about how to work in this project.
