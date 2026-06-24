import base64
from abc import ABC, abstractmethod
from typing import Optional

from openai import OpenAI

from app.config import settings
from app.models import ExpenseParsed


class AIClient(ABC):
    @abstractmethod
    def parse_expense(
        self,
        text: Optional[str],
        image_bytes: Optional[bytes],
        content_type: str = "image/jpeg",
    ) -> list[ExpenseParsed]:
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

    def parse_expense(
        self,
        text: Optional[str],
        image_bytes: Optional[bytes],
        content_type: str = "image/jpeg",
    ) -> list[ExpenseParsed]:
        content: list[dict] = []

        if image_bytes:
            # Receipt image → always single expense (one shop = one category)
            if text:
                content.append({"type": "text", "text": text})
            b64 = base64.b64encode(image_bytes).decode("utf-8")
            content.append({
                "type": "image_url",
                "image_url": {"url": f"data:{content_type};base64,{b64}"},
            })
            messages = [
                {
                    "role": "system",
                    "content": (
                        "You extract expense data from a receipt image. "
                        "The receipt is from one shop so treat it as a single expense. "
                        "Respond with JSON only: "
                        '{"amount": float, "category": str, "date": "YYYY-MM-DD", "description": str}. '
                        "Use today's date if not specified. "
                        "Input may be in Burmese (Myanmar Unicode). "
                        "Always respond in the JSON format above regardless of input language."
                    ),
                },
                {"role": "user", "content": content},
            ]
            resp = self._client.chat.completions.create(
                model=self._vision_model,
                messages=messages,
                response_format={"type": "json_object"},
            )
            raw = resp.choices[0].message.content
            if not raw:
                raise ValueError("AI returned empty response")
            return [ExpenseParsed.model_validate_json(raw)]

        else:
            # Text-only → may contain multiple expenses of different categories, split them
            content.append({"type": "text", "text": text})
            messages = [
                {
                    "role": "system",
                    "content": (
                        "You extract expense data from user input, which may be in Burmese (Myanmar Unicode) or English. "
                        "The input may describe one or more expenses. "
                        "If the input mentions multiple expenses that belong to DIFFERENT categories, "
                        "split them into separate items. "
                        "If multiple items clearly belong to the same category (e.g. several foods from one meal), "
                        "group them as one expense with a combined amount. "
                        "Respond with JSON only in this exact format: "
                        '{"expenses": [{"amount": float, "category": str, "date": "YYYY-MM-DD", "description": str}]}. '
                        "Use today's date if not specified. "
                        "Always respond in the JSON format above regardless of input language."
                    ),
                },
                {"role": "user", "content": content},
            ]
            resp = self._client.chat.completions.create(
                model=self._text_model,
                messages=messages,
                response_format={"type": "json_object"},
            )
            raw = resp.choices[0].message.content
            if not raw:
                raise ValueError("AI returned empty response")

            import json
            parsed = json.loads(raw)
            expenses_data = parsed.get("expenses", [])
            if not expenses_data:
                raise ValueError("AI returned no expenses in response")
            return [ExpenseParsed.model_validate(e) for e in expenses_data]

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