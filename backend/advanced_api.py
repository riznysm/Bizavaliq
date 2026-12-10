from fastapi import (
    Depends,
    File,
    HTTPException,
    Query,
    UploadFile,
)

from backend.ml_api import app
from backend.auth_api import CurrentUser, require_trusted_origin

from backend.ml.prepare_sales_data import (
    generate_historical_data,
)

from backend.ml.business_analysis import (
    MAX_BYTES,
    analyze,
    read_csv,
)


@app.get("/api/analytics/demo")
def analyze_demo(
    user: CurrentUser,

    months: int = Query(
        default=6,
        ge=1,
        le=12,
    ),
):

    data = generate_historical_data()

    return {
        "source": "Sample business data",
        **analyze(data, months),
    }


@app.post("/api/analytics/history", dependencies=[Depends(require_trusted_origin)])
def analyze_history(
    user: CurrentUser,

    file: UploadFile = File(...),

    months: int = Query(
        default=6,
        ge=1,
        le=12,
    ),
):

    try:

        filename = file.filename or ""

        if not filename.lower().endswith(".csv"):

            raise HTTPException(
                status_code=400,
                detail="Please select a CSV file.",
            )

        raw = file.file.read(MAX_BYTES + 1)

        if len(raw) > MAX_BYTES:

            raise HTTPException(
                status_code=413,
                detail="The file must not exceed 2 MiB.",
            )

        data = read_csv(raw)

        result = analyze(data, months)

        return {
            "source": "Your historical business data",
            **result,
        }

    except ValueError as exc:

        raise HTTPException(
            status_code=422,
            detail=str(exc),
        ) from exc

    finally:

        file.file.close()