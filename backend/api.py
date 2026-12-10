
import logging

from decimal import Decimal

import psycopg

from fastapi import (
    FastAPI,
    HTTPException,
    Request
)

from fastapi.encoders import jsonable_encoder

from fastapi.exceptions import (
    RequestValidationError
)

from fastapi.responses import JSONResponse

from fastapi.middleware.cors import CORSMiddleware

from backend.repository import (
    get_all_datasets,
    get_products_by_dataset
)

from backend.analytics import analyze_business

from backend.upload_api import router as upload_router

from backend.auth_api import (
    router as auth_router,
    CurrentUser
)


logger = logging.getLogger(__name__)


app = FastAPI(
    title="Bizavaliq API",
    description="Business Intelligence Platform",
    version="0.3.0"
)


app.add_middleware(
    CORSMiddleware,

    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],

    allow_credentials=True,

    allow_methods=[
        "GET",
        "POST"
    ],

    allow_headers=[
        "Content-Type"
    ]
)


@app.middleware("http")
async def prevent_private_caching(
    request: Request,
    call_next
):

    response = await call_next(request)

    if request.url.path.startswith("/api/"):

        response.headers[
            "Cache-Control"
        ] = "no-store"

    return response


@app.exception_handler(RequestValidationError)
async def validation_error_handler(
    request: Request,
    error: RequestValidationError
):

    safe_errors = []

    for item in error.errors():

        safe_errors.append({
            "loc": item["loc"],
            "msg": item["msg"],
            "type": item["type"]
        })

    return JSONResponse(
        status_code=422,
        content={
            "detail": safe_errors
        },
        headers={
            "Cache-Control": "no-store"
        }
    )


@app.get("/")
def home():

    return {
        "application": "Bizavaliq",
        "message": "Turn data into decisions",
        "status": "running"
    }


@app.get(
    "/api/datasets",
    tags=["Business Analytics"]
)
def list_datasets(
    user: CurrentUser
):

    try:

        rows = get_all_datasets(
            owner_user_id=user["user_id"]
        )

        datasets = []

        for row in rows:

            datasets.append({
                "dataset_id": row[0],
                "dataset_name": row[1],
                "created_at": row[2]
            })

        return {
            "total_datasets": len(datasets),
            "datasets": datasets
        }

    except (
        psycopg.Error,
        ValueError
    ) as error:

        logger.error(
            "Dataset lookup failed: %s",
            type(error).__name__
        )

        raise HTTPException(
            status_code=503,
            detail="Database unavailable."
        ) from error


@app.get(
    "/api/datasets/{dataset_id}/analytics",
    tags=["Business Analytics"]
)
def dataset_analytics(

    dataset_id: int,

    user: CurrentUser

):

    if not 1 <= dataset_id <= 2147483647:

        raise HTTPException(
            status_code=400,
            detail="Invalid dataset ID."
        )


    try:

        products = get_products_by_dataset(

            dataset_id,

            owner_user_id=user["user_id"]

        )

    except (
        psycopg.Error,
        ValueError
    ) as error:

        logger.error(
            "Analytics lookup failed: %s",
            type(error).__name__
        )

        raise HTTPException(
            status_code=503,
            detail="Database unavailable."
        ) from error


    if not products:

        raise HTTPException(
            status_code=404,
            detail="Dataset not found or empty."
        )


    report = analyze_business(
        products
    )


    if report["profit_margin"] is not None:

        report["profit_margin"] = round(
            report["profit_margin"],
            2
        )


    return jsonable_encoder(

        {
            "dataset_id": dataset_id,
            "report": report
        },

        custom_encoder={
            Decimal: str
        }

    )


app.include_router(
    auth_router
)

app.include_router(
    upload_router
)
