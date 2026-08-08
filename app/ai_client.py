from abc import ABC, abstractmethod
from datetime import date

from openai import OpenAI

from app.config import settings
from app.models import DEFAULT_CATEGORIES, TransactionParsed


class AIClient(ABC):
    @abstractmethod
    def parse_transaction(self, text: str) -> TransactionParsed:
        ...

    @abstractmethod
    def generate_summary(self, transactions: list[dict]) -> str:
        ...


class DashScopeClient(AIClient):
    def __init__(self) -> None:
        self._client = OpenAI(
            base_url=settings.dashscope_base_url,
            api_key=settings.dashscope_api_key,
        )
        self._text_model = settings.qwen_text_model

    def parse_transaction(self, text: str) -> TransactionParsed:
        categories = ", ".join(DEFAULT_CATEGORIES)
        today = date.today().isoformat()
        messages = [
            {
                "role": "system",
                "content": (
                    "You extract exactly one financial transaction from user input. "
                    "Input may be Burmese (Myanmar Unicode) or English. "
                    f"Today is {today}. Resolve relative dates such as 'today' to YYYY-MM-DD. "
                    "Respond with JSON only in this exact format: "
                    '{"amount": number, "transaction_type": "income" | "expense", '
                    '"category": string, "description": string, '
                    '"transaction_date": "YYYY-MM-DD"}. '
                    f"Choose one preferred category whenever possible: {categories}. "
                    "Normalize Breakfast, Meal, and Morning Food to Food. "
                    "Use Other only when no preferred category fits. "
                    "Do not return multiple transactions."
                ),
            },
            {"role": "user", "content": text},
        ]
        response = self._client.chat.completions.create(
            model=self._text_model,
            messages=messages,
            response_format={"type": "json_object"},
        )
        raw = response.choices[0].message.content
        if not raw:
            raise ValueError("AI returned empty response")
        return TransactionParsed.model_validate_json(raw)

    def generate_summary(self, transactions: list[dict]) -> str:
        lines = "\n".join(
            "- "
            f"{transaction['transaction_date']}: {transaction['description']} "
            f"({transaction['transaction_type']}, {transaction['category']}) "
            f"{transaction['amount']}"
            for transaction in transactions
        )
        messages = [
            {
                "role": "system",
                "content": (
                    "You are a financial assistant. Summarize the month's income and "
                    "expenses briefly, highlighting categories and cash-flow patterns."
                ),
            },
            {
                "role": "user",
                "content": (
                    "Here are this month's transactions:\n"
                    f"{lines}\nProvide a short, clear summary."
                ),
            },
        ]
        response = self._client.chat.completions.create(
            model=self._text_model,
            messages=messages,
        )
        return response.choices[0].message.content or "No summary available."


def get_ai_client() -> AIClient:
    return DashScopeClient()
