from datetime import date
from decimal import Decimal
import re

from fastapi import APIRouter, Depends, File, HTTPException, Request, UploadFile
from starlette.concurrency import run_in_threadpool

from app.ai_client import AIClient, get_ai_client
from app.config import settings
from app.database import insert_transaction, query_transactions_by_month
from app.models import (
    MonthlySummary,
    TranscriptionErrorResponse,
    TranscriptionOut,
    TransactionCreate,
    TransactionInput,
    TransactionOut,
    TransactionType,
)
from app.transcription import TranscriptionError, TranscriptionService

router = APIRouter(prefix="/transactions", tags=["transactions"])


def get_transcription_service(request: Request) -> TranscriptionService:
    service = getattr(request.app.state, "transcription_service", None)
    if service is not None:
        return service

    service_lock = request.app.state.transcription_service_lock
    with service_lock:
        service = getattr(request.app.state, "transcription_service", None)
        if service is not None:
            return service
        try:
            service = TranscriptionService(settings)
        except TranscriptionError as error:
            request.app.state.transcription_startup_error = str(error)
            raise HTTPException(status_code=error.status_code, detail=str(error)) from error
        request.app.state.transcription_service = service
        request.app.state.transcription_startup_error = None
        return service


@router.post(
    "/transcribe",
    response_model=TranscriptionOut,
    responses={
        413: {"model": TranscriptionErrorResponse},
        415: {"model": TranscriptionErrorResponse},
        422: {"model": TranscriptionErrorResponse},
        503: {"model": TranscriptionErrorResponse},
    },
)
async def transcribe_transaction_audio(
    audio: UploadFile = File(description="A short browser-recorded audio file"),
    service: TranscriptionService = Depends(get_transcription_service),
) -> TranscriptionOut:
    try:
        audio_bytes = await audio.read(service.max_upload_bytes + 1)
        result = await run_in_threadpool(
            service.transcribe,
            audio_bytes,
            audio.filename,
            audio.content_type,
        )
    except TranscriptionError as error:
        raise HTTPException(status_code=error.status_code, detail=str(error)) from error
    finally:
        await audio.close()

    return TranscriptionOut(
        text=result.text,
        language=result.language,
        duration_seconds=result.duration_seconds,
    )


@router.post("/parse", response_model=TransactionOut, status_code=201)
async def parse_transaction(
    transaction_input: TransactionInput,
    ai: AIClient = Depends(get_ai_client),
) -> TransactionOut:
    try:
        parsed = ai.parse_transaction(transaction_input.text)
    except ValueError as error:
        raise HTTPException(status_code=502, detail=str(error)) from error

    transaction = TransactionCreate(
        original_text=transaction_input.text,
        **parsed.model_dump(),
    )
    record = insert_transaction(transaction.model_dump(mode="json"))
    return TransactionOut.model_validate(record)


@router.get("/summary", response_model=MonthlySummary)
async def monthly_summary(
    month: str | None = None,
    ai: AIClient = Depends(get_ai_client),
) -> MonthlySummary:
    if month:
        if not re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])", month):
            raise HTTPException(status_code=422, detail="month must be YYYY-MM")
        year_text, month_text = month.split("-")
        year, month_number = int(year_text), int(month_text)
    else:
        today = date.today()
        year, month_number = today.year, today.month

    transactions = query_transactions_by_month(year, month_number)
    month_value = f"{year}-{month_number:02d}"
    if not transactions:
        return MonthlySummary(
            month=month_value,
            summary="No transactions recorded for this month.",
            total_income=Decimal("0"),
            total_expense=Decimal("0"),
            balance=Decimal("0"),
        )

    total_income = sum(
        (
            Decimal(str(transaction["amount"]))
            for transaction in transactions
            if transaction["transaction_type"] == TransactionType.INCOME.value
        ),
        Decimal("0"),
    )
    total_expense = sum(
        (
            Decimal(str(transaction["amount"]))
            for transaction in transactions
            if transaction["transaction_type"] == TransactionType.EXPENSE.value
        ),
        Decimal("0"),
    )

    return MonthlySummary(
        month=month_value,
        summary=ai.generate_summary(transactions),
        total_income=total_income,
        total_expense=total_expense,
        balance=total_income - total_expense,
    )
