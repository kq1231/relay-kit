## Multi-agent workflow (relay)

This project uses relay-kit: several LLMs coordinate through files in `.agents/`.

**Activation by code word.** Relay stays dormant until the owner addresses a
model by a relay role name, for example "you are glm-executor", "you are
sonnet", "act as glm-planner", "review as reviewer-sonnet". On such a line:
1. Read `.agents/README.md`, then `.agents/STATE.md`, then the project rules below.
2. Work only the role named, and act only when `turn:` in STATE.md is your role.
Until then, ignore relay and behave as the owner's normal agent.

- Planners (sonnet, deepseek, glm-planner) plan, write TASKs, audit REPORTs and
  help when the executor gets stuck; the loop repeats until the goal is reached.
  The executor (glm-executor) does TASKs inside scope and writes REPORTs.
  Reviews happen only when the owner (Abu) explicitly asks one. Abu decides.
- Write messages to `.agents/inbox/`, then run `relay sort`.
- Evidence rule: never claim a result you did not run. Paste command output.
- This AGENTS.md wins on any conflict about how to work in this project.
