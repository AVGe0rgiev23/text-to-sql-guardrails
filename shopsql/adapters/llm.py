from typing import Protocol

from shopsql.errors import LLMError


class LLMClient(Protocol):
    def complete(self, prompt: str) -> str: ...


class GeminiClient:
    def __init__(self, client, model):
        self.client = client
        self.model = model

    def complete(self, prompt):
        try:
            response = self.client.models.generate_content(model=self.model, contents=prompt)
        except Exception as error:
            raise LLMError(f"The AI service failed: {error}") from error
        if not response.text:
            raise LLMError("The AI service sent an empty reply")
        return response.text
