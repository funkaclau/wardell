
import requests


class OllamaClient:
    def __init__(
        self,
        model="qwen3:4b",
        base_url="http://localhost:11434"
    ):
        self.model = model
        self.base_url = base_url.rstrip("/")

    def chat(self, messages):
        """Send a conversation to Ollama and return its response."""

        response = requests.post(
            f"{self.base_url}/api/chat",
            json={
                "model": self.model,
                "messages": messages,
                "stream": False
            },
            timeout=120
        )

        response.raise_for_status()

        data = response.json()

        return data["message"]["content"]
