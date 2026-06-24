import re
from datetime import date

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile

from app.ai_client import AIClient, get_ai_client
from app.database import insert_expense, query_expenses_by_month
from app.models import ExpenseOut, MonthlySummary

router = APIRouter(prefix="/expenses", tags=["expenses"])


@router.post("/parse", status_code=201)
async def parse_expense(
    text: str = Form(None),
    image: UploadFile = File(None),
    ai: AIClient = Depends(get_ai_client),
) -> list[ExpenseOut]:
    if not text and not image:
        raise HTTPException(status_code=422, detail="Provide text or image input")

    image_bytes = None
    content_type = "image/jpeg"
    if image:
        image_bytes = await image.read()
        if image.content_type:
            content_type = image.content_type

    try:
        parsed_list = ai.parse_expense(text, image_bytes, content_type)
    except ValueError as e:
        raise HTTPException(status_code=502, detail=str(e))

    results = []
    for parsed in parsed_list:
        record = insert_expense(parsed.model_dump(mode="json"))
        results.append(ExpenseOut(**record))

    return results


@router.get("/summary")
async def monthly_summary(
    month: str | None = None,
    ai: AIClient = Depends(get_ai_client),
) -> MonthlySummary:
    if month:
        if not re.match(r"^\d{4}-(0[1-9]|1[0-2])$", month):
            raise HTTPException(status_code=422, detail="month must be YYYY-MM")
        year_s, month_s = month.split("-")
        year, mon = int(year_s), int(month_s)
    else:
        today = date.today()
        year, mon = today.year, today.month

    expenses = query_expenses_by_month(year, mon)
    if not expenses:
        return MonthlySummary(
            month=f"{year}-{mon:02d}",
            summary="No expenses recorded for this month.",
            total_expenses=0,
            total_amount=0.0,
        )

    summary_text = ai.generate_summary(expenses)
    total_amount = sum(e["amount"] for e in expenses)

    return MonthlySummary(
        month=f"{year}-{mon:02d}",
        summary=summary_text,
        total_expenses=len(expenses),
        total_amount=total_amount,
    )
