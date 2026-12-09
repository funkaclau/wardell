from dataclasses import dataclass


@dataclass
class WardellConfig:
    model: str = "qwen3:4b"
    ollama_url: str = "http://localhost:11434"
    database_path: str = "wardell.db"

    default_system_prompt: str = (
        "You are Wardell, a helpful AI assistant. "
        "Answer clearly and accurately."
    )