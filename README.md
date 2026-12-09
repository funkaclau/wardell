# Wardell

**A modular, locally operated AI personal assistant.**

Wardell is an experimental Python project focused on building an extensible AI assistant capable of interacting with external tools, managing information and performing autonomous tasks.

The project uses locally hosted language models through Ollama, with Python handling orchestration, integrations and application logic.

## Current Features

- Local LLM integration through Ollama.
- Provider-independent model interface.
- Conversation management.
- SQLite database integration.
- Persistent conversation storage.
- Configurable system instructions.
- Configurable conversation context management.
- Modular Python architecture.
- Automated tests using pytest.

## Planned Development

- Tool registry and function calling.
- Modular research capabilities.
- Web research and information retrieval.
- Email and productivity integrations.
- Blockchain data analysis.
- Autonomous research workflows.
- User-configurable capabilities and preferences.

## Technology Stack

- Python 3.12+
- Ollama
- SQLite
- Requests
- Pytest

## Installation

Clone the repository:

```bash
git clone YOUR_REPOSITORY_URL
cd wardell
```

Create a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
pip install -e .
```

Make sure Ollama is installed and running, with a compatible model available.

## Configuration

Wardell can be configured through environment variables.

| Variable | Default | Description |
|---|---|---|
| `WARDELL_PROVIDER` | `ollama` | Model provider |
| `WARDELL_MODEL` | `qwen3:4b` | Model name |
| `WARDELL_OLLAMA_URL` | `http://localhost:11434` | Ollama server URL |
| `WARDELL_TIMEOUT` | `120` | Model request timeout in seconds |
| `WARDELL_DATABASE_PATH` | `wardell.db` | SQLite database location |
| `WARDELL_MAX_INPUT_TOKENS` | `4096` | Maximum estimated context size |
| `WARDELL_SYSTEM_INSTRUCTIONS` | Default instructions | Custom system instructions |

Environment variables can be configured in your shell or deployment environment.

## Python API

Wardell can be used as a standalone application or imported into other Python applications.

Basic example:

```python
from wardell.application import Wardell

wardell = Wardell()

conversation = wardell.new_conversation()

response = wardell.ask(
    conversation,
    "Hello, Wardell!"
)

print(response)
```

Applications can inject their own model providers, database instances and context strategies.

## Conversation Context

Wardell maintains conversation history in SQLite.

Before sending messages to the model, a context strategy selects which messages should be included.

The default `RecentMessageContext` strategy:

- Preserves the system message.
- Preserves the current user message.
- Prioritizes recent conversation history.
- Respects a configurable estimated token budget.

Token counts are currently estimated using approximately four characters per token. This is an approximation, not a model-specific tokenizer.

Custom context strategies can be injected through the Wardell application constructor.

## Running Tests

```bash
pytest -v
```

## Project Philosophy

Wardell is developed incrementally, prioritizing modularity, transparency, reliability and practical functionality.

The objective is not simply to create another chatbot, but to build an extensible personal AI system capable of reasoning, using tools and carrying out useful tasks.

---

*Early-stage experimental project. Under active development.*