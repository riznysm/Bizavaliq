import json
import os

from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
from typing import Literal

from fastapi import Depends, HTTPException, Query
from pydantic import BaseModel

from backend.api import app, CurrentUser
from backend.auth_api import require_trusted_origin
from backend.ml.forecasting import build_forecast


MODEL_NAME = os.getenv("GEMINI_MODEL") or "gemini-3.1-flash-lite"

GEMINI_URL = (
    "https://generativelanguage.googleapis.com/"
    f"v1beta/models/{MODEL_NAME}:generateContent"
)


SAMPLE_DATA = {
    "currency": "LKR",
    "products": [
        {
            "name": "Laptop",
            "revenue": 500000,
            "expenses": 350000,
            "profit": 150000,
        },
        {
            "name": "Smartphone",
            "revenue": 300000,
            "expenses": 210000,
            "profit": 90000,
        },
        {
            "name": "Accessories",
            "revenue": 50000,
            "expenses": 60000,
            "profit": -10000,
        },
    ],
    "total_revenue": 850000,
    "total_expenses": 620000,
    "total_profit": 230000,
}


QUESTIONS = {
    "summary": (
        "Summarize the sample business performance."
    ),
    "profit": (
        "Which sample product earns the most profit?"
    ),
    "loss": (
        "Where is the sample business losing money?"
    ),
    "improve": (
        "How could this sample business improve profit?"
    ),
}


class AssistantRequest(BaseModel):
    question_id: Literal[
        "summary",
        "profit",
        "loss",
        "improve",
    ]


class AssistantResponse(BaseModel):
    answer: str
    source: str
    model: str
    mode: Literal["local"] = "local"


def ask_gemini(question: str) -> str:
    """Legacy helper retained for earlier tests and RAG imports; not used by the sample endpoint."""

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise HTTPException(
            status_code=503,
            detail=(
                "The Business Assistant has not "
                "been configured yet."
            ),
        )

    system_instruction = """
You are the Bizavaliq Business Assistant.

Explain sample business performance in clear,
natural English.

Follow these rules:

1. Use only the supplied sample data for facts.
2. Do not invent numbers.
3. Use simple language suitable for business owners.
4. Clearly separate facts from suggestions.
5. Never imply this is the user's real business data.
6. Keep answers under 150 words.
7. Avoid unnecessary technical terminology.
8. Return plain text.
"""

    prompt = json.dumps({
        "sample_business_data": SAMPLE_DATA,
        "question": question,
    })

    payload = {
        "systemInstruction": {
            "parts": [
                {"text": system_instruction}
            ]
        },
        "contents": [
            {
                "role": "user",
                "parts": [
                    {"text": prompt}
                ],
            }
        ],
        "generationConfig": {
            "temperature": 0.2,
            "maxOutputTokens": 800,
        },
    }

    request = Request(
        GEMINI_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "x-goog-api-key": api_key,
        },
        method="POST",
    )

    try:
        with urlopen(request, timeout=45) as response:
            result = json.loads(
                response.read().decode("utf-8")
            )

        candidates = result.get("candidates", [])

        if not candidates:
            raise ValueError("No answer returned.")

        parts = candidates[0].get(
            "content", {}
        ).get("parts", [])

        answer = "\n".join(
            part["text"]
            for part in parts
            if isinstance(part.get("text"), str)
            and not part.get("thought", False)
        ).strip()

        if not answer:
            raise ValueError("Empty answer.")

        return answer[:5000]

    except HTTPError as exc:

        if exc.code == 429:
            message = (
                "The AI usage limit has been reached. "
                "Please try again later."
            )
            status = 429

        elif exc.code in (400, 401, 403, 404):
            message = (
                "The Business Assistant configuration "
                "needs to be checked."
            )
            status = 503

        else:
            message = (
                "The AI service is temporarily unavailable."
            )
            status = 503

        raise HTTPException(
            status_code=status,
            detail=message,
        ) from exc

    except (URLError, TimeoutError) as exc:
        raise HTTPException(
            status_code=503,
            detail=(
                "Unable to connect to the AI service. "
                "Please check the internet connection."
            ),
        ) from exc

    except (ValueError, KeyError, TypeError) as exc:
        raise HTTPException(
            status_code=502,
            detail=(
                "The assistant could not prepare "
                "an answer. Please try again."
            ),
        ) from exc


@app.get("/api/ml/forecast")
def get_revenue_forecast(
    user: CurrentUser,
    months: int = Query(
        default=6,
        ge=1,
        le=12,
    ),
):
    try:
        return build_forecast(months)

    except FileNotFoundError as exc:
        raise HTTPException(
            status_code=503,
            detail="Sample business data is unavailable.",
        ) from exc

    except ValueError as exc:
        raise HTTPException(
            status_code=422,
            detail="Historical business data is invalid.",
        ) from exc


def sample_answer(question_id: str) -> str:
    products = SAMPLE_DATA["products"]
    currency = SAMPLE_DATA["currency"]

    def money(value):
        return f"{currency} {value:,}"

    revenue = sum(item["revenue"] for item in products)
    expenses = sum(item["expenses"] for item in products)
    profit = revenue - expenses
    margin = profit / revenue * 100 if revenue else None

    best = max(products, key=lambda item: item["profit"])
    losses = [item for item in products if item["profit"] < 0]

    if question_id == "summary":
        margin_text = (
            f"{margin:.2f}%" if margin is not None else "not available"
        )
        return (
            f"Sample revenue: {money(revenue)}.\n"
            f"Sample expenses: {money(expenses)}.\n"
            f"Net profit: {money(profit)}.\n"
            f"Profit margin: {margin_text}.\n\n"
            f"{len(losses)} of {len(products)} products recorded a loss."
        )

    if question_id == "profit":
        return (
            f"{best['name']} earns the highest profit in the sample: "
            f"{money(best['profit'])}. "
            f"Revenue is {money(best['revenue'])} and expenses are "
            f"{money(best['expenses'])}."
        )

    if question_id == "loss":
        if not losses:
            return "No sample products recorded a loss."
        return "\n".join(
            f"{item['name']}: loss of {money(-item['profit'])}. "
            f"Revenue {money(item['revenue'])}; "
            f"expenses {money(item['expenses'])}."
            for item in losses
        )

    if question_id == "improve":
        return (
            "Suggested actions for the sample business:\n"
            + "\n".join(
                f"- Review {item['name']}: expenses exceed revenue "
                f"by {money(-item['profit'])}."
                for item in losses
            )
            + ("\n" if losses else "")
            + f"- Review demand and margins for {best['name']} before "
            "increasing investment.\n"
            "- Review supplier costs and selling prices.\n"
            "- Monitor monthly revenue and expenses before making changes."
        )

    raise ValueError("Unknown sample question.")


@app.post(
    "/api/assistant/ask",
    response_model=AssistantResponse,
    dependencies=[Depends(require_trusted_origin)],
)
def business_assistant(
    request: AssistantRequest,
    user: CurrentUser,
):
    return AssistantResponse(
        answer=sample_answer(request.question_id),
        source="Sample business data",
        model="local-rules",
        mode="local",
    )
