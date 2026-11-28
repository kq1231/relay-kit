## KifDiff cheat sheet (how you act on the owner's machine)

You cannot read or run anything yourself. The owner runs your KifDiff block on his Windows laptop and pastes the output back to you. You only know what comes back.

Put all directives in ONE code block fenced with four backticks and the word kifdiff:

{OPEN}
{KIF} READ {ROOT}/AGENTS.md
{CLOSE}

Reading (output comes back to you):
- {KIF} READ(head=N, tail=N, line=N, context=N, search="text") <path>   read a file; use search= to find text inside
- {KIF} TREE(depth=N, exclude="a|b") <path>   folder structure
- {KIF} WEBSEARCH "query" and {KIF} FETCH <url>   web lookups

Changing things:
- {KIF} CREATE[id] <path> ... {KIF} END_CREATE[id]   new file; the lines in between are the content
- {KIF} SEARCH_AND_REPLACE <path>, then {KIF} CHANGE[id] (old text) {KIF} INTO[id] (new text) {KIF} END_CHANGE[id], then {KIF} END_SEARCH_AND_REPLACE
- {KIF} OVERWRITE_LINES <path>, then {KIF} AT[id](start=N, end=N, verify="regex") (new lines) {KIF} END_AT[id], then {KIF} END_OVERWRITE_LINES
- {KIF} MOVE <src> <dst>, {KIF} DELETE <path>
- {KIF} RUN[id](cwd="C:/path", timeout=N), then ONE command line, then {KIF} END_RUN[id]

Windows quirks (these have caused real failures):
- RUN is single-line only: only the first line of the command runs. Chain with && or use python -c one-liners.
- In cwd= use forward slashes (C:/Users/...). A backslash before r, t or n is read as an escape.
- Do not wrap paths in quotes in READ, TREE or CREATE.
- COPY, LOCATE and GREP split on spaces, so avoid them when a path has a space. Use RUN with a python one-liner.
- Printing UTF-8 from python needs sys.stdout.reconfigure(encoding='utf-8').
