# Wardell

**A modular, locally operated AI personal assistant.**

Wardell is an experimental Python project focused on building an extensible AI assistant capable of interacting with external tools, managing information and performing autonomous tasks.

The project uses locally hosted language models through Ollama, with Python handling orchestration, integrations and application logic.

## Current Features

- Local LLM integration through Ollama.
- Conversation management.
- SQLite database integration.
- Persistent conversation storage.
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

## Running Tests

```bash
pytest -v
```

## Project Philosophy

Wardell is developed incrementally, prioritizing modularity, transparency, reliability and practical functionality.

The objective is not simply to create another chatbot, but to build an extensible personal AI system capable of reasoning, using tools and carrying out useful tasks.

---

*Early-stage experimental project. Under active development.*
