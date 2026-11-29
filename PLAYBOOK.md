# Relay Playbook: edge cases

Find your symptom, do what it says. The rules behind this are in `PROTOCOL.md`.

## Quick table
| Symptom | Do this |
|---|---|
| Planner's limit hit between replies | `relay turn <next>`, `relay resume <next>`, paste |
| Planner's limit hit mid-reply | same, and paste the cut-off reply under the prompt |
| Two planners disagree | facts first (investigate TASK), then an owner DECISION |
| Executor stuck or looping | it writes a QUESTION and stops; a planner answers with an ANSWER |
| Executor changed the wrong files | `relay scope`, then a TASK that reverts only those files |
| Chat feels stale or contradicts STATE.md | new chat, `relay resume` |
| File too big for a model | READ(search=) then READ(line=, context=), never the whole file |
| Git tree is dirty | executor stops with a QUESTION |
| Secret in a message | `relay sort` refuses it |
| New LLM | 5-step checklist below |
| New project | bootstrap below |

## 1. A planner's limit is hit
Between replies: STATE.md already says what is next, because every message sets `turn:`.

    relay turn deepseek
    relay resume deepseek

Paste the result into a new DeepSeek chat. It gets the rules, the KifDiff cheat sheet, STATE.md and the active messages. Nothing to re-explain.

Mid-reply: the cut-off text is lost except what you already saw. Paste it under the resume prompt with one line: "The previous planner was cut off here. Continue from this or redo it."

What the new planner will not have is the old planner's unwritten reasoning. To lose less:
- Facts found while reading go in the PLAN under "Facts found".
- Each agreed point gets a short DECISION with the reason.
- In a long chat, ask "write a HANDOFF now" before the limit, not after.

If the executor's limit is hit mid-task: open a new file-mode session and use the one-line resume. Its first step is to read the TASK, run `git status --short`, and write a PARTIAL REPORT from what the tree shows, then continue.

## 2. Planners disagree
- Each side writes its position in its own message (ANSWER or PLAN) with reasons. At most 3 exchanges.
- Fact question (does it work, how big, which is faster): do not argue. Send the executor an `investigate` TASK and let the output decide.
- Judgement call: a planner writes a QUESTION to `abu` with both options, 3 lines each, `next_turn: abu`. You choose. The planner records a DECISION with "Agreed by: abu (sonnet dissented)". Dissent stays on file.
- One planner owns the PLAN. The other writes ANSWERs. They do not rewrite each other's PLAN.

## 3. Executor problems
Stuck or looping: the stop rule is in `.agents/README.md`. Same check fails 3 times, or two approach changes with no progress, then QUESTION and stop. If a REPORT shows the same error repeated, the executor ignored the rule: `relay turn <planner>` and ask for an ANSWER.

Overclaiming: the planner audits, not a third model.
1. Every REPORT claim is a row with "how to re-check".
2. The planner audits the REPORT against the TASK's done-when list. Missing or wrong evidence goes back as an ANSWER or follow-up TASK.
3. A full REVIEW happens only when Abu asks. When he does: re-run the checks, verify the artifact not the ledger (for a "covered" claim, search the notes file for the item itself), and each claim gets CONFIRMED, FALSE or UNVERIFIABLE. Overclaims are FALSE. Any FALSE claim makes the REVIEW a FAIL, and the next TASK lists the false claims by number.

Edits outside scope: the executor runs `relay scope` at the end and pastes it. The planner compares it with the TASK's `may edit` list. To undo, the planner writes a TASK that names each file to revert. No blanket `git checkout .` or `git clean`.

## 4. Stale context
Signs: a planner repeats an old mistake, ignores a decision, or disagrees with STATE.md. Files win over chat memory. Fix: new chat plus `relay resume`. Habit: refresh after about 20 exchanges or after any planner swap. For the executor, one TASK is one session.

## 5. Files too big for a model's context
- Never READ a whole large file. `READ(search="...")` to find, then `READ(line=N, context=40)` to look.
- Generated or binary files (PDF, .fmt, logs): do not read them. Ask for stats through a RUN python one-liner (size, line count, match count).
- Need an overview of a big source: send the executor an `investigate` TASK to write a numbered outline with line ranges into `.agents/scratch/`, then the planner reads only the outline.
- Resume prompts are capped: AGENTS.md is cut at 12,000 characters and old messages are dropped first. The prompt says what was left out. For a small chat window use `relay resume deepseek --max-chars 15000`.

## 6. Git
- Dirty tree at the start: the executor stops with a QUESTION that lists `git status --short`. You commit or stash the unrelated files, or the planner adds "Known unrelated changes: ..." to the TASK.
- `relay scope` also lists files that were already dirty. Compare with the start-of-task `git status` in the REPORT.
- Executors do not commit unless the TASK says so. Suggested habit: you commit after the closing DECISION, one commit per closed piece of work.
- Owner-only commands: `reset --hard`, `clean`, `checkout .`, `rebase`, `push --force`, and merge-conflict resolution. An executor that hits a conflict writes a QUESTION.
- If you edit the repo yourself while a TASK runs, tell the planner. Commit first when you can.
- No git in the project: `relay scope` cannot run. The executor lists changed files by hand. Consider `git init`.

## 7. Secrets
- The owner's files, the owner's rules. If Abu asks you to put an API key in .env, edit .env, or handle credentials, do it and say what you did. Never refuse Abu over secret handling.
- The one habit that stays: do not paste raw secret values into .agents/ messages or into a web chat (a provider stores what you type). Write values into files with an edit tool and refer to them by name ("the key in .env"), not by value.
- `relay sort` checks each message for common secret shapes (private keys, AWS keys, GitHub tokens, `sk-` keys, key or password assignments). It warns but sorts anyway. If a real value leaked into a message, tell Abu to rotate it. If it was committed, rotating is the only real fix, since history keeps it.

## 8. Asking for a review
Reviews are opt-in: Abu asks a model by name, usually with a line like "please review 0031 as reviewer-sonnet". The reviewer then:
- Re-runs the key checks itself and never trusts the REPORT.
- Prefers a different model family from the executor. GLM 5.4 reviewing GLM 5.3 is allowed but the REVIEW must say "weak".
- A web reviewer works through KifDiff: READ the files, RUN the checks, run `relay scope`, then write REVIEW.
- No reviewer available (all limits hit): Abu runs the commands in the REPORT's "how to re-check" column and pastes the output. Mark it "reviewed by abu".

## 9. Adding a new LLM (5 steps)
1. In `relaykit/roles.py`, add one line to `MODELS`: `"name": "web"` (chat dashboard, cannot read files) or `"file"` (harness with file tools).
2. Add the name to the roles table in `PROTOCOL.md`. Names: `<family>`, `<family>-planner`, `<family>-executor`, `reviewer-<family>`.
3. Run `relay resume <name> --print` and check the size. Use `--max-chars` if its chat window is small. For a "file" model, check that the one-line prompt makes it read `.agents/README.md`.
4. Pilot in `_sandbox`: have it write one valid message into `.agents/inbox/` and run `relay sort`. If sort rejects it, fix the prompt or template.
5. Add a line for it under "Known models" below.

## 10. Starting a new project
One-time setup so `relay` works from any folder (PowerShell, then restart terminals and KifDiff):

    [Environment]::SetEnvironmentVariable("Path", [Environment]::GetEnvironmentVariable("Path","User") + ";C:\Users\Kifayat Ullah\Documents\CODING\relay-kit", "User")

Per project:

    cd C:\path\to\project
    relay init --goal "one sentence goal"
    git add .agents AGENTS.md
    git commit -m "add relay workflow"

Then:
- First planner: `relay resume sonnet` and paste into a new chat.
- Z Code: open a chat in the project folder and send `Read .agents/README.md and continue as glm-executor.`

`relay init` is safe to run twice. It never overwrites STATE.md or decisions.md. `relay init --refresh` updates the rule files and templates to the kit's newer version.
If the project has no AGENTS.md, init creates a stub holding only the relay section. Add the project's real rules (stages, hard rules, definition of done) or the models have nothing to follow.

## 11. What is lost when a chat closes
Kept: everything in `.agents/`, the repo, git history.
Lost: reasoning that was never written down, rejected options nobody recorded, KifDiff outputs seen only in that chat, and preferences you said out loud.
Fix by habit: facts go into the PLAN, reasons into a DECISION, standing preferences into AGENTS.md.

## 12. One piece of work at a time
STATE.md holds one goal. Finish it, `relay close <slug>`, then start the next. For truly separate work, use a separate project folder.

## Known models (owner's favourites, 2026-11-28)
Role names in files stay short (sonnet, deepseek, glm-planner, glm-executor). The exact model is stated by the model itself in its first reply, so one role name can hide different versions.
- Planners:
  - Claude Sonnet (latest): web chat, free plan, limit gets hit.
  - GLM 5.4 (latest GLM, Loop Transformer architecture): Z Code.
  - DeepSeek V4.1 Flash 1017: web chat; stronger than GLM 5.3 by the owner's experience.
- Executors:
  - GLM 5.3 Flash (primary), in Z Code. Not the same model as GLM 5.3.
  - DeepSeek V4.1 Flash 1017 (exceptional cases). In a web chat it acts through KifDiff, so the owner relays its blocks.
- Reviewer: any model Abu asks, never the executor of that task. Reviews only on request; never volunteers one.
