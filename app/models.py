from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel, Field


class ExpenseInput(BaseModel):
    text: Optional[str] = None
    image: Optional[str] = None


class ExpenseParsed(BaseModel):
    amount: float = Field(gt=0)
    category: str = Field(min_length=1)
    date: date
    description: str = Field(min_length=1)


class ExpenseOut(ExpenseParsed):
    id: int
    created_at: datetime


class MonthlySummary(BaseModel):
    month: str
    summary: str
    total_expenses: int
    total_amount: float


class ErrorResponse(BaseModel):
    detail: str
