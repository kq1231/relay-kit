# .agents - read this first

This folder is how LLMs coordinate on this project. Follow it exactly.
Full protocol: relay-kit `PROTOCOL.md` (v0.3). The rules you need are below.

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

## Roles
- planner (sonnet, deepseek, glm-planner): plans, writes TASKs, answers QUESTIONs
- executor (glm-executor): does a TASK inside its scope, writes a REPORT
- verifier: any model that is NOT the executor of that task; writes VERIFY
- owner (abu): decides

## Rules
- Messages are immutable. Never edit a numbered message; write a new one.
- Write new messages to `inbox/<TYPE>-<slug>.md`, then run `relay sort`.
- Header `stage:` (optional): planning, delegated, executing, verifying, closed.
  Use `executing` on an execute TASK, `verifying` on a REPORT, `closed` on a
  DECISION that accepts or drops the work (then run `relay close <slug>`).
- Message types: PLAN, TASK, REPORT, QUESTION, ANSWER, DECISION, HANDOFF, VERIFY.
  Templates are in `.agents/templates/`.
- Stay inside the TASK scope. Declare any out-of-scope change in the REPORT.
- Paste real command output as evidence. Never claim a result you did not run.
- Stuck, unsure, or tree dirty with unrelated changes: write a QUESTION and stop.
- Stop rule: if the same check fails 3 times, or you changed approach twice
  without progress, write a QUESTION and stop. Do not loop.
- Before an execute TASK, run `git status --short` and paste it in the REPORT.
  When done, run `relay scope` and paste its output in the REPORT.
- Never write secrets into any message.
- When the owner must paste something into another model's chat (a summary,
  a question, a prompt), put that text in its own code block so it is one
  click to copy. Never leave it inside normal prose.
