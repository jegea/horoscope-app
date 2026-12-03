from typing import Protocol


class LLMClient(Protocol):
    """Common interface for language model providers."""

    def generate_text(self, prompt: str) -> str:
        """Generate text from a prompt."""
        ...