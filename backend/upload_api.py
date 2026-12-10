
import logging

from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import BadZipFile
from decimal import DecimalException
from typing import Annotated

import psycopg

from openpyxl.utils.exceptions import (
    InvalidFileException
)

from fastapi import (
    APIRouter,
    UploadFile,
    File,
    Form,
    Depends,
    HTTPException
)

from backend.config import DemoCapacityError
from backend.data_loader import load_products

from backend.repository import save_dataset

from backend.auth_api import (
    CurrentUser,
    require_trusted_origin
)


logger = logging.getLogger(__name__)


router = APIRouter(
    prefix="/api",
    tags=["Dataset Upload"]
)


MAX_FILE_SIZE = 5 * 1024 * 1024

ALLOWED_EXTENSIONS = {
    ".csv",
    ".xlsx"
}


@router.post(
    "/datasets/upload",
    status_code=201,
    dependencies=[
        Depends(require_trusted_origin)
    ]
)
def upload_dataset(

    user: CurrentUser,

    file: Annotated[UploadFile, File()],

    dataset_name: Annotated[str, Form()]

):

    dataset_name = dataset_name.strip()

    if not dataset_name or len(dataset_name) > 150:

        raise HTTPException(
            status_code=400,
            detail=(
                "Dataset name must contain "
                "1 to 150 characters."
            )
        )


    extension = Path(
        file.filename or ""
    ).suffix.lower()


    if extension not in ALLOWED_EXTENSIONS:

        raise HTTPException(
            status_code=415,
            detail=(
                "Only CSV and XLSX files "
                "are supported."
            )
        )


    try:

        content = file.file.read(
            MAX_FILE_SIZE + 1
        )

        if not content:

            raise HTTPException(
                status_code=400,
                detail="The uploaded file is empty."
            )

        if len(content) > MAX_FILE_SIZE:

            raise HTTPException(
                status_code=413,
                detail=(
                    "File size must not "
                    "exceed 5 MiB."
                )
            )


        with TemporaryDirectory() as folder:

            temporary_path = (
                Path(folder)
                / f"dataset{extension}"
            )

            temporary_path.write_bytes(
                content
            )

            products = load_products(
                temporary_path
            )


        dataset_id = save_dataset(

            dataset_name,

            products,

            owner_user_id=user["user_id"]

        )


        return {
            "message": "Dataset uploaded successfully.",
            "dataset_id": dataset_id,
            "dataset_name": dataset_name,
            "products_imported": len(products),
            "analytics_url": (
                f"/api/datasets/{dataset_id}/analytics"
            )
        }


    except DemoCapacityError as error:
        raise HTTPException(status_code=409, detail=str(error)) from error

    except (
        ValueError,
        BadZipFile,
        InvalidFileException,
        DecimalException
    ) as error:

        raise HTTPException(
            status_code=400,
            detail=f"Invalid dataset: {error}"
        ) from error


    except psycopg.Error as error:

        logger.error(
            "Dataset import failed: %s",
            type(error).__name__
        )

        raise HTTPException(
            status_code=503,
            detail="Unable to save the dataset."
        ) from error


    except OSError as error:

        logger.error(
            "File processing failed: %s",
            type(error).__name__
        )

        raise HTTPException(
            status_code=500,
            detail="Unable to process the file."
        ) from error
