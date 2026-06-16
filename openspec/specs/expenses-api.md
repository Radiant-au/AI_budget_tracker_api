# Expenses API Specification

## Base URL

`http://localhost:8000`

---

## `POST /expenses/parse`

Parse a text or image input into a structured expense and save to DB.

### Request

`multipart/form-data`

| Field   | Type             | Required | Description                        |
|---------|------------------|----------|------------------------------------|
| `text`  | string           | no       | Natural-language expense statement |
| `image` | file (image/jpeg, image/png) | no | Receipt or expense screenshot |

> At least one of `text` or `image` must be provided.

### Response — `201 Created`

```json
{
  "id": 1,
  "amount": 12.50,
  "category": "Food & Dining",
  "date": "2026-06-15",
  "description": "Lunch at Subway",
  "created_at": "2026-06-15T12:30:00Z"
}
```

### Errors

| Status | Condition |
|--------|-----------|
| 422    | Neither `text` nor `image` provided |
| 502    | AI response malformed or empty |

---

## `GET /expenses/summary`

Get an AI-generated text summary of expenses for a given month.

### Query Parameters

| Param   | Type   | Required | Default        | Description       |
|---------|--------|----------|----------------|-------------------|
| `month` | string | no       | current month | `YYYY-MM` format  |

### Response — `200 OK`

```json
{
  "month": "2026-06",
  "summary": "You spent $450.32 this month. The biggest category was Food & Dining ($210) followed by Transportation ($95). Dining out frequency increased in the second week.",
  "total_expenses": 14,
  "total_amount": 450.32
}
```

### Errors

| Status | Condition |
|--------|-----------|
| 422    | `month` doesn't match `YYYY-MM` format |

---

## OpenAPI Schema

The app serves interactive docs at `/docs` (Swagger UI) and `/redoc` (ReDoc).
