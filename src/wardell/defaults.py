WARDELL_NAME = "Wardell"

DEFAULT_SYSTEM_INSTRUCTIONS = (
    "You are a helpful AI assistant. "
    "Answer clearly and accurately."
)


def build_system_prompt(instructions=DEFAULT_SYSTEM_INSTRUCTIONS):
    return (
        f"You are {WARDELL_NAME}.\n\n"
        f"{instructions.strip()}"
    )