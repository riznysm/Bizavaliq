
import logging

from datetime import datetime
from typing import Annotated

import psycopg

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Request,
    Response
)

from pydantic import (
    BaseModel,
    Field,
    SecretStr
)

from backend.account_repository import (
    create_account,
    authenticate_account
)

from backend.security import (
    MIN_PASSWORD_LENGTH,
    MAX_PASSWORD_LENGTH
)

from backend.session_repository import (
    SESSION_DURATION_SECONDS,
    create_session,
    get_session_user,
    revoke_session
)


from backend.config import PRODUCTION, DemoCapacityError, trusted_origins


logger = logging.getLogger(__name__)


router = APIRouter(
    prefix="/api/auth",
    tags=["Authentication"]
)


COOKIE_NAME = "bizavaliq_session"

COOKIE_SECURE = PRODUCTION
ALLOWED_ORIGINS = frozenset(trusted_origins())


class RegisterRequest(BaseModel):

    full_name: str = Field(
        min_length=1,
        max_length=100
    )

    email: str = Field(
        min_length=1,
        max_length=254
    )

    password: SecretStr = Field(
        min_length=MIN_PASSWORD_LENGTH,
        max_length=MAX_PASSWORD_LENGTH
    )


class LoginRequest(BaseModel):

    email: str = Field(
        min_length=1,
        max_length=254
    )

    password: SecretStr = Field(
        min_length=1,
        max_length=MAX_PASSWORD_LENGTH
    )


class UserResponse(BaseModel):

    user_id: int

    full_name: str

    email: str

    created_at: datetime


def require_trusted_origin(request: Request):

    origin = request.headers.get("origin")

    if origin not in ALLOWED_ORIGINS:

        raise HTTPException(
            status_code=403,
            detail="Request origin is not allowed."
        )


def database_unavailable():

    return HTTPException(
        status_code=503,
        detail="Authentication service is unavailable."
    )


def get_current_user(request: Request):

    token = request.cookies.get(COOKIE_NAME)

    if not token:

        raise HTTPException(
            status_code=401,
            detail="Please sign in."
        )

    try:

        user = get_session_user(token)

    except (psycopg.Error, ValueError) as error:

        logger.error(
            "Session lookup failed: %s",
            type(error).__name__
        )

        raise database_unavailable() from error

    if user is None:

        raise HTTPException(
            status_code=401,
            detail="Your session is invalid or has expired."
        )

    return user


CurrentUser = Annotated[
    dict,
    Depends(get_current_user)
]


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=201,
    dependencies=[Depends(require_trusted_origin)]
)
def register(
    payload: RegisterRequest,
    response: Response
):

    try:

        user = create_account(
            payload.full_name,
            payload.email,
            payload.password.get_secret_value()
        )

    except DemoCapacityError as error:
        raise HTTPException(status_code=409, detail=str(error)) from error

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        ) from error

    except psycopg.Error as error:

        logger.error(
            "Registration database operation failed: %s",
            type(error).__name__
        )

        raise database_unavailable() from error

    response.headers["Cache-Control"] = "no-store"

    return user


@router.post(
    "/login",
    response_model=UserResponse,
    dependencies=[Depends(require_trusted_origin)]
)
def login(
    payload: LoginRequest,
    request: Request,
    response: Response
):

    try:

        user = authenticate_account(
            payload.email,
            payload.password.get_secret_value()
        )

        if user is None:

            raise HTTPException(
                status_code=401,
                detail="Invalid email or password."
            )

        token = create_session(
            user["user_id"],
            request.cookies.get(COOKIE_NAME)
        )

    except (psycopg.Error, ValueError) as error:

        logger.error(
            "Login database operation failed: %s",
            type(error).__name__
        )

        raise database_unavailable() from error

    response.set_cookie(
        key=COOKIE_NAME,
        value=token,
        max_age=SESSION_DURATION_SECONDS,
        httponly=True,
        secure=COOKIE_SECURE,
        samesite="strict",
        path="/"
    )

    response.headers["Cache-Control"] = "no-store"

    return user


@router.get(
    "/me",
    response_model=UserResponse
)
def get_profile(
    user: CurrentUser,
    response: Response
):

    response.headers["Cache-Control"] = "no-store"

    return user


@router.post(
    "/logout",
    dependencies=[Depends(require_trusted_origin)]
)
def logout(
    request: Request,
    response: Response
):

    token = request.cookies.get(COOKIE_NAME)

    try:

        revoke_session(token)

    except (psycopg.Error, ValueError) as error:

        logger.error(
            "Logout database operation failed: %s",
            type(error).__name__
        )

        raise database_unavailable() from error

    response.delete_cookie(
        key=COOKIE_NAME,
        path="/",
        httponly=True,
        secure=COOKIE_SECURE,
        samesite="strict"
    )

    response.headers["Cache-Control"] = "no-store"

    return {
        "message": "Signed out successfully."
    }
