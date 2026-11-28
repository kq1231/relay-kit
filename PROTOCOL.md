# Relay Protocol v0.5

## Principles
1. Files are the memory. Chats forget, files do not. If it is not in
   `.agents/`, it does not exist for the next model.
2. One turn owner at a time. Models never work in parallel on the same task.
3. Messages are immutable. Correct a mistake with a new message, never an edit.
4. Evidence over claims. A result without pasted command output is not a result.
5. The verifier is never the executor of the same task.
6. Simple over clever. Plain markdown, small Python, nothing to host.

## Roles
| Role | Who | Does | Does not |
|---|---|---|---|
| Owner | Abu | decides, relays between chats and repo | |
| Planner | Sonnet, DeepSeek V4.1 Flash 1017, GLM 5.4 | plans, writes TASKs, answers QUESTIONs, reads REPORTs | bulk edits |
| Executor | Z Code + GLM 5.3 Flash (primary); DeepSeek V4.1 Flash 1017 in exceptional cases | does a TASK inside its scope, writes REPORT | change the plan, touch files outside scope |
| Verifier | any model except the task's executor | re-checks claims independently, writes VERIFY | trust the REPORT |

A model can hold different roles on different tasks. It can never be executor
and verifier of the same task.

## Where state lives (inside each project)
    .agents/
      README.md     entry point and condensed rules (every model reads this first)
      STATE.md      goal, stage, whose turn, next step, open items
      decisions.md  one line per agreed decision
      inbox/        new messages land here, unnumbered
      messages/     numbered, immutable: 0001-PLAN.md, 0002-TASK.md ...

STATE.md is the single source of truth for "where are we". The project's
AGENTS.md stays the rulebook for how to work in that project.

## Message types
| Type | From | To | Purpose | Must contain |
|---|---|---|---|---|
| PLAN | planner | planner, owner | agreed approach | goal, steps, risks, who agreed |
| TASK | planner | executor | precise work order | goal, files to read, scope, done-when, report format |
| REPORT | executor | planner, verifier | result with evidence | result, diff stat, checks run (pasted), claims table, out-of-scope edits |
| QUESTION | any | planner | blocked or unsure | question, what was tried, options |
| ANSWER | planner | asker | reply to a QUESTION | answer, short reasoning |
| DECISION | planner | all | closes a debate | what, why, who agreed, supersedes |
| HANDOFF | outgoing planner | next planner | continue without re-explaining | goal, state, decisions, open items, first action, traps |
| VERIFY | verifier | planner, owner | independent check | method, verdict per claim, PASS or FAIL |

A TASK has a kind: `investigate` (read-only: run code, research, inspect the
repo, report findings) or `execute` (change files).

## Message format
Every message starts with this header. `id` is added by `relay sort`.

    ---
    type: TASK
    from: sonnet
    to: glm-executor
    re: 0004
    next_turn: glm-executor
    ---

Names: `abu`, `sonnet`, `deepseek`, `glm-planner`, `glm-executor`,
`verifier-<model>`. Filename in the inbox: `<TYPE>-<short-slug>.md`.

Optional header line `stage:` (planning, delegated, executing, verifying,
closed) sets the stage in STATE.md. Use `executing` on an execute TASK,
`verifying` on a REPORT, `planning` on a PLAN, an ANSWER or an investigate
TASK, and `closed` on a DECISION that accepts or drops the work.

## Turn rule
`STATE.md` has a `turn:` line. Only that role acts. When a message arrives, its
`next_turn:` becomes the new `turn:`. `relay sort` does this automatically.

## Lifecycle of one piece of work
1. Plan: planner A drafts, may ask planner B for a second opinion (2-3
   exchanges). While planning, either can send the executor an `investigate`
   TASK and must read its REPORT before deciding. Planners agree on a PLAN.
2. Delegate: the PLAN becomes a TASK (a file, not chat text).
3. Execute: executor works inside scope and writes a REPORT. If stuck it writes
   a QUESTION and stops.
4. Verify: a different model reads the files and re-runs the key checks, then
   writes VERIFY.
5. Close: planner writes a DECISION (accept, rework, or drop) and updates STATE.

## Delivery: how a message gets into the repo
- Web planner (cannot touch files): the reply is a kifdiff block that creates
  `.agents/inbox/<TYPE>-<slug>.md`, and ends with one single-line RUN of
  `relay sort`. One paste of the reply into KifDiff delivers it.
- Z Code executor: writes to `.agents/inbox/` and runs `relay sort` itself.
- Fallback if `relay` is not on PATH: create the file in `.agents/messages/`
  with the next free number from STATE.md and update STATE.md by hand.

## Task rules (scope)
- A TASK lists `may edit` paths and `must not touch` paths. Everything else is
  read-only.
- The executor lists every file it changed. Changes outside scope must be
  declared in the REPORT, never hidden.
- One TASK = one stage or one change. No jumping ahead.
- At the end of an execute TASK, run `relay scope` and paste its output in the REPORT.

## Evidence rules
- Paste real command output (exit code plus key lines), do not summarise it.
- Every claim in a REPORT is a row: claim, evidence, how to re-check.
- Numbers come from running code, never from memory or estimates.
- "Done" means the done-when list of the TASK is satisfied and shown.

## Verification rules
- The verifier runs `relay scope` itself and compares it with the REPORT.
- The verifier reads the files and runs the checks itself. It does not trust
  the REPORT. It does not read other verifiers' VERIFY files before writing its own.
- Each claim gets CONFIRMED, FALSE or UNVERIFIABLE. Overclaims are FALSE.
- Different model than the executor. If only one model is available, say so in
  VERIFY and mark the verdict as weak.

## Secrets and git
- Never put secrets (.env, keys, tokens) in `.agents/` or in any message.
- Before an `execute` TASK, the executor runs `git status --short`. If the tree
  is dirty with unrelated changes, it stops and writes a QUESTION.
- `.agents/` is committed with the project. Messages are never rewritten.

## Roster and identity
- STATE.md has a `roster:` line: the models active in this session. The owner
  sets it with `relay roster <names>` and changes it when a planner is swapped.
  The verifier is chosen from the roster and is never the task's executor.
- Every model starts its first reply with "I am <real model name>, acting as
  <role>". If the real model does not match the role, it says so and stops.
- A model that says "give this to <model>" names only roster members. If it
  needs someone else, it asks the owner.

## Text for the owner to paste elsewhere
When a model wants the owner to paste something into another model's chat (a
summary, a consult question, a prompt), it puts that text in its own code
block. One click to copy, no editing. Applies to every role, every chat.

## Closing and cleanup
- Nothing is deleted automatically. Finished work is archived, not removed.
- When a DECISION accepts or drops a piece of work, the planner's block ends
  with `relay close`. It moves that work's messages to
  `.agents/archive/<date>-<slug>/`, adds one line to `archive/INDEX.md`, and
  resets STATE.md. Archived work is not part of resume prompts.
- Scratch files (logs, test output, temporary data) go in `.agents/scratch/`.
  It is gitignored, and `relay close` clears it.
- Only the owner deletes from `archive/`, using `relay prune --older-than <N>d`,
  which asks before removing anything. No LLM deletes archived files.

## Windows quirks for KifDiff blocks
- In `cwd=` use forward slashes (`C:/Users/...`). A backslash before `r`, `t`
  or `n` (as in `\relay-kit`) is read as an escape and the folder name breaks.
- RUN is single-line only. COPY, LOCATE and GREP split on spaces.
- Paths in READ, TREE and CREATE must not be wrapped in quotes.

## Edge cases
See `PLAYBOOK.md`: limit hit, planners disagree, stuck or overclaiming
executor, scope violations, huge files, git trouble, secrets, adding a new
LLM, bootstrapping a project, and what is lost when a chat closes.
