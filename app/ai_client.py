import base64
from abc import ABC, abstractmethod
from typing import Optional

from openai import OpenAI

from app.config import settings
from app.models import ExpenseParsed


class AIClient(ABC):
    @abstractmethod
    def parse_expense(self, text: Optional[str], image_bytes: Optional[bytes], content_type: str = "image/jpeg") -> ExpenseParsed:
        ...

    @abstractmethod
    def generate_summary(self, expenses: list[dict]) -> str:
        ...


class DashScopeClient(AIClient):
    def __init__(self) -> None:
        self._client = OpenAI(
            base_url=settings.dashscope_base_url,
            api_key=settings.dashscope_api_key,
        )
        self._vision_model = settings.qwen_vision_model
        self._text_model = settings.qwen_text_model

    def parse_expense(self, text: Optional[str], image_bytes: Optional[bytes], content_type: str = "image/jpeg") -> ExpenseParsed:
        content: list[dict] = []
        if text:
            content.append({"type": "text", "text": text})
        if image_bytes:
            b64 = base64.b64encode(image_bytes).decode("utf-8")
            content.append({
                "type": "image_url",
                "image_url": {"url": f"data:{content_type};base64,{b64}"},
            })

        model = self._vision_model if image_bytes else self._text_model

        messages = [
            {
                "role": "system",
                "content": (
                    "You extract expense data from user input. "
                    "Respond with JSON only: "
                    '{"amount": float, "category": str, "date": "YYYY-MM-DD", "description": str}. '
                    "Use today's date if not specified."
                ),
            },
            {"role": "user", "content": content},
        ]
        resp = self._client.chat.completions.create(
            model=model, messages=messages, response_format={"type": "json_object"}
        )
        raw = resp.choices[0].message.content
        if not raw:
            raise ValueError("AI returned empty response")
        return ExpenseParsed.model_validate_json(raw)

    def generate_summary(self, expenses: list[dict]) -> str:
        lines = "\n".join(
            f"- {e['date']}: {e['description']} ({e['category']}) ${e['amount']:.2f}"
            for e in expenses
        )
        total = sum(e["amount"] for e in expenses)
        messages = [
            {
                "role": "system",
                "content": "You are a financial assistant. Summarize the month's spending briefly.",
            },
            {
                "role": "user",
                "content": (
                    f"Here are my expenses for the month (total: ${total:.2f}):\n{lines}\n"
                    "Provide a short summary highlighting the biggest categories and any patterns."
                ),
            },
        ]
        resp = self._client.chat.completions.create(
            model=self._text_model, messages=messages
        )
        return resp.choices[0].message.content or "No summary available."


def get_ai_client() -> AIClient:
    return DashScopeClient()
