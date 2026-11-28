---
type: REPORT
from: glm-executor
to: <planner>
re: <TASK id>
next_turn: <verifier-model>
stage: verifying
---
# REPORT: <title>

(Investigate TASK? Use `next_turn: <planner>` and `stage: planning` in the header above, not the verifier.)

## Result
<DONE | PARTIAL | BLOCKED>

## What changed
<paste: git status --short and git diff --stat>

## Checks run
| command | exit code | key output (pasted, not summarised) |
|---|---|---|

## Claims
| # | claim | evidence (file:line or output) | how to re-check |
|---|---|---|---|

## Not done or unsure
-

## Scope check
<paste the output of: relay scope>

## Out-of-scope edits
<none, or list each file and why>
