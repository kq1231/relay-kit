"""Which models can read files, and what kind of role a name means."""

# One line per model family. To add a new LLM, add one line here.
#   "web"  = lives in a chat dashboard, cannot read files: needs a full pasted prompt.
#   "file" = lives in a harness with file tools: one line is enough.
MODELS = {
    "sonnet": "web",
    "deepseek": "web",
    "glm": "file",
}


def family(role):
    name = role[len("verifier-"):] if role.startswith("verifier-") else role
    return name.split("-")[0]


def mode_of(role):
    return MODELS.get(family(role))


def kind_of(role):
    if role.endswith("-executor"):
        return "executor"
    if role.startswith("verifier-"):
        return "verifier"
    return "planner"
