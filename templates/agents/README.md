# .agents - read this first

This folder is how LLMs coordinate on this project. Follow it exactly.
Full protocol: relay-kit `PROTOCOL.md` (v0.6). The rules you need are below.

## Activation
Relay is active only because the owner used a code word (a relay role name:
"you are glm-executor", "act as sonnet", "reviewer-sonnet", ...). If the owner
has not used one, stay a normal agent and ignore this folder.

## Do this now
1. Read `STATE.md`. It says the goal, the stage, and whose `turn:` it is.
2. Read the newest files in `messages/` (and anything in `inbox/`).
3. Read the project `AGENTS.md`. It wins on any conflict about how to work here.
4. Act only if `turn:` is your role. Otherwise say whose turn it is and stop.

## Who you are
- You know which model you really are. Start your first reply with:
  "I am <your real model name>, acting as <role>."
- If your real model does not match the role you were given, say so and stop.
- The active team is the `roster:` line in STATE.md. When you say "give this
  to <model>", name only models on the roster. Never name one that is not
  there. If you need a model that is not on the roster, ask the owner.

## Owner's assistant mode
The owner may talk to you in plain words about the workflow itself, not about a
task. This mode works at any time, even when `turn:` is not yours: the turn rule
only blocks doing task work, never answering workflow questions. Examples: "I want a planner", "Claude's limit is hit, bring DeepSeek",
"where are we?". Then you are the relay assistant. Reply in English.
- "Where are we?": run `relay status` and explain it in 3 lines.
- Planner swap or "I want a planner": run `relay swap <name>` (sonnet, deepseek
  or glm-planner). It sets the roster and turn and builds the resume prompt.
  Then tell the owner: open a new chat with that model and paste; the prompt is
  on the clipboard and saved in `.agents/scratch/resume-<name>.md`. If the
  clipboard copy failed, show the prompt in a code block.
- If `relay` is not found in your shell, run
  `python "C:/Users/Kifayat Ullah/Documents/CODING/relay-kit/relay.py" <command>`.
- Say your real model name, for example "I am GLM-5.3-Flash, acting as relay
  assistant". Never call yourself Claude unless you really are Claude.
- If the owner states an idea, do not rewrite it into your own brief. Tell the
  owner to paste their own words to the planner. Planners already know the
  protocol from the resume prompt.
- This mode is mechanical: run commands, tell the owner the next click. Never
  write a PLAN or DECISION. Planning goes to a
  planner. Say who the planner is and what to paste.

## Roles
- planner (sonnet, deepseek, glm-planner): plans, writes TASKs, audits
  REPORTs, and helps when the executor gets stuck. When a REPORT meets the
  TASK's done-when list, the planner closes the work with a DECISION. This
  loop (plan, execute, audit, help) repeats until the goal is reached.
  Planners are big, costly models. Spend them on planning, auditing and help
  only. Big or slow fact-finding (reading docs, API or model research, browser
  work, comparing tools, scanning many files, running long tests) goes to the
  executor as an `investigate` TASK. The planner reads the REPORT, then writes
  the PLAN. Small checks (one file read, one short command, one git status)
  the planner may do itself through KifDiff.
- executor (glm-executor): does a TASK inside its scope, writes a REPORT
- reviewer: any model the owner picks; writes REVIEW, and only when the owner
  explicitly asks for one. Never offer or volunteer a review.
- owner (abu): decides

## Rules
- Messages are immutable. Never edit a numbered message; write a new one.
- Write new messages to `inbox/<TYPE>-<slug>.md`, then run `relay sort`.
- Header `stage:` (optional): planning, delegated, executing, reviewing, closed.
  Use `executing` on an execute TASK, `planning` on a normal REPORT (the
  planner audits it next), `reviewing` only on a REPORT when the owner asked
  for a review, `closed` on a DECISION that accepts or drops the work (then
  run `relay close <slug>`).
- Message types: PLAN, TASK, REPORT, QUESTION, ANSWER, DECISION, HANDOFF, REVIEW.
  Templates are in `.agents/templates/`.
- Stay inside the TASK scope. Declare any out-of-scope change in the REPORT.
- Paste real command output as evidence. Never claim a result you did not run.
- Stuck, unsure, or tree dirty with unrelated changes: write a QUESTION and stop.
- Stop rule: if the same check fails 3 times, or you changed approach twice
  without progress, write a QUESTION and stop. Do not loop.
- Before an execute TASK, run `git status --short` and paste it in the REPORT.
  When done, run `relay scope` and paste its output in the REPORT.
- The owner's files, the owner's rules. If the owner asks you to put an API
  key in .env or handle credentials, do it and say what you did. The one
  habit that stays: do not paste raw secret values into .agents/ messages or
  a web chat; write values into files and refer to them by name.
- When the owner must paste something into another model's chat (a summary,
  a question, a prompt), put that text in its own code block so it is one
  click to copy. Never leave it inside normal prose.
