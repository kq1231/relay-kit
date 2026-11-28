# relay-kit: how to use it (one page)

## One-time setup (PowerShell, then restart terminals and KifDiff)
    [Environment]::SetEnvironmentVariable("Path", [Environment]::GetEnvironmentVariable("Path","User") + ";C:\Users\Kifayat Ullah\Documents\CODING\relay-kit", "User")

## Start a new project (1 minute)
    cd C:\path\to\project
    relay init --goal "one sentence goal"
    relay roster sonnet glm-planner glm-executor

## Daily loop
1. Planner chat (Sonnet or DeepSeek):
   - In your own terminal run: relay resume sonnet   (it copies the prompt)
   - Paste it into a new chat and say what you want.
2. The planner answers with a kifdiff block. Run it in KifDiff. It saves the message and numbers it.
   Paste KifDiff's output back into the chat.
3. When the planner has written a TASK, open Z Code (GLM 5.3 Flash) in the project and send:
       Read .agents/README.md and continue as glm-executor.
4. When GLM finishes, tell the planner. It reads the REPORT and re-checks it.

## Planner limit hit
    relay roster deepseek glm-planner glm-executor
    relay turn deepseek
    relay resume deepseek
Paste into a new DeepSeek chat. Nothing to re-explain.

## Other commands
    relay status              where are we, whose turn
    relay scope               files changed outside the TASK scope
    relay close <name>        archive finished work (moves, never deletes)

Run relay resume in your own terminal, not through KifDiff (KifDiff overwrites the clipboard).
Full rules: PROTOCOL.md. Problems: PLAYBOOK.md.
