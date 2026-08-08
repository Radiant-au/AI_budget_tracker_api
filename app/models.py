from datetime import date, datetime
from decimal import Decimal
from enum import Enum

from pydantic import BaseModel, Field, field_validator


DEFAULT_CATEGORIES = [
    # Expense categories
    "Shopping",
    "Food",
    "Phone",
    "Entertainment",
    "Education",
    "Beauty",
    "Sports",
    "Social",
    "Transportation",
    "Clothing",
    "Car",
    "Alcohol",
    "Cigarettes",
    "Electronics",
    "Travel",
    "Health",
    "Pets",
    "Repairs",
    "Housing",
    "Home",
    "Gifts",
    "Donations",
    "Lottery",
    "Snacks",
    "Kids",
    "Vegetables",
    "Fruits",

    # Income categories
    "Salary",
    "Investments",
    "Part-Time",
    "Bonus",
    "Others",
]

DEFAULT_BURMESE_CATEGORIES = [
    # အသုံးစရိတ် အမျိုးအစားများ
    "ဈေးဝယ်ခြင်း",
    "အစားအသောက်",
    "ဖုန်း",
    "ဖျော်ဖြေရေး",
    "ပညာရေး",
    "အလှအပ",
    "အားကစား",
    "လူမှုရေး",
    "သွားလာရေး",
    "အဝတ်အထည်",
    "ကား",
    "အရက်သေစာ",
    "ဆေးလိပ်",
    "လျှပ်စစ်ပစ္စည်း",
    "ခရီးသွားခြင်း",
    "ကျန်းမာရေး",
    "အိမ်မွေးတိရစ္ဆာန်",
    "ပြင်ဆင်ထိန်းသိမ်းမှု",
    "အိမ်ရာ",
    "အိမ်သုံးစရိတ်",
    "လက်ဆောင်များ",
    "အလှူအတန်း",
    "ထီ",
    "မုန့်ပဲသရေစာ",
    "ကလေး",
    "ဟင်းသီးဟင်းရွက်",
    "သစ်သီးဝလံ",

    # ဝင်ငွေ အမျိုးအစားများ
    "လစာ",
    "ရင်းနှီးမြှုပ်နှံမှု",
    "အချိန်ပိုင်းလုပ်ငန်း",
    "ဆုကြေးငွေ",
    "အခြား",
]


class TransactionType(str, Enum):
    INCOME = "income"
    EXPENSE = "expense"


class TransactionInput(BaseModel):
    text: str = Field(min_length=1)

    @field_validator("text")
    @classmethod
    def text_must_not_be_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("text must not be blank")
        return value


class TranscriptionOut(BaseModel):
    text: str = Field(min_length=1)
    language: str = Field(min_length=1)
    duration_seconds: float = Field(ge=0)

    @field_validator("text", "language")
    @classmethod
    def transcription_fields_must_not_be_blank(cls, value: str) -> str:
        normalized = value.strip()
        if not normalized:
            raise ValueError("transcription fields must not be blank")
        return normalized


class TransactionParsed(BaseModel):
    amount: Decimal = Field(gt=0)
    transaction_type: TransactionType
    category: str = Field(min_length=1)
    description: str = Field(min_length=1)
    transaction_date: date

    @field_validator("category")
    @classmethod
    def category_must_be_preferred(cls, value: str) -> str:
        if value not in DEFAULT_CATEGORIES:
            raise ValueError("category must be one of the preferred categories")
        return value


class TransactionCreate(TransactionParsed):
    original_text: str = Field(min_length=1)


class TransactionOut(TransactionCreate):
    id: int
    created_at: datetime


class MonthlySummary(BaseModel):
    month: str
    summary: str
    total_income: Decimal
    total_expense: Decimal
    balance: Decimal


class ErrorResponse(BaseModel):
    detail: str


class TranscriptionErrorResponse(ErrorResponse):
    pass
