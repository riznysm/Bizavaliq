from collections import deque
from threading import Lock
from time import monotonic
from typing import Literal

from fastapi import Depends, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from backend.advanced_api import app
from backend.api import FRONTEND_DIR

from backend.auth_api import (
    CurrentUser,
    require_trusted_origin,
)

from backend.assistant_service import (
    answer_question,
    enabled,
)

from backend.local_knowledge import local_answer


REQUEST_TIMES = deque()
REQUEST_LOCK = Lock()

MAX_REQUESTS_PER_MINUTE = 4
MAX_REQUESTS_PER_HOUR = 30


class KnowledgeQuestion(BaseModel):
    question: str = Field(
        min_length=3,
        max_length=500,
    )

    consent: bool = False

    mode: Literal["local", "cloud"] = "cloud"


def cloud_request_allowed():
    now = monotonic()

    with REQUEST_LOCK:
        while (
            REQUEST_TIMES
            and REQUEST_TIMES[0] <= now - 3600
        ):
            REQUEST_TIMES.popleft()

        recent = sum(
            timestamp > now - 60
            for timestamp in REQUEST_TIMES
        )

        if (
            recent >= MAX_REQUESTS_PER_MINUTE
            or len(REQUEST_TIMES)
            >= MAX_REQUESTS_PER_HOUR
        ):
            return False

        REQUEST_TIMES.append(now)

        return True


@app.post(
    "/api/knowledge/ask",
    tags=["Business Knowledge"],
    dependencies=[
        Depends(require_trusted_origin)
    ],
)
def knowledge_assistant(
    request: KnowledgeQuestion,
    user: CurrentUser,
):
    question = request.question.strip()

    if len(question) < 3:
        raise HTTPException(
            status_code=422,
            detail="Please enter a valid question.",
        )

    if request.mode == "local":
        return answer_question(
            question,
            mode="local",
        )

    if not request.consent:
        raise HTTPException(
            status_code=400,
            detail=(
                "Please confirm that your question "
                "can be processed by the AI service."
            ),
        )

    if (
        enabled("BIZAVALIQ_CLOUD_AI")
        and not cloud_request_allowed()
    ):
        return local_answer(
            question,
            notice=(
                "Online AI usage limit reached. "
                "Showing local knowledge instead."
            ),
        )

    return answer_question(
        question,
        mode="cloud",
    )

if FRONTEND_DIR:
    app.mount("/", StaticFiles(directory=FRONTEND_DIR), name="frontend")
