from collections import deque
from threading import Lock
from time import monotonic

from starlette.exceptions import HTTPException
from starlette.responses import JSONResponse


BODY_LIMITS = {
    "/api/datasets/upload": 5 * 1024 * 1024 + 64 * 1024,
    "/api/analytics/history": 2 * 1024 * 1024 + 64 * 1024,
}
AUTH_LIMITS = {"/api/auth/login": 30, "/api/auth/register": 12}


class RequestLimits:
    """Bound request bodies before multipart parsing and protect password hashing."""

    def __init__(self, app, origins, production=False):
        self.app = app
        self.production = production
        self.origins = {origin.encode("ascii") for origin in origins}
        self.attempts = {path: deque() for path in AUTH_LIMITS}
        self.lock = Lock()

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http" or scope["method"] != "POST":
            await self.app(scope, receive, send)
            return

        path = scope["path"]
        headers = dict(scope["headers"])
        if path.startswith("/api/") and headers.get(b"origin") not in self.origins:
            await JSONResponse(
                {"detail": "Request origin is not allowed."}, status_code=403
            )(scope, receive, send)
            return

        limit = BODY_LIMITS.get(path, 16 * 1024)
        length = headers.get(b"content-length", b"")
        if length.isdigit() and int(length) > limit:
            await JSONResponse(
                {"detail": "Request body is too large."}, status_code=413
            )(scope, receive, send)
            return

        if self.production and path in AUTH_LIMITS:
            now = monotonic()
            with self.lock:
                attempts = self.attempts[path]
                while attempts and attempts[0] <= now - 60:
                    attempts.popleft()
                allowed = len(attempts) < AUTH_LIMITS[path]
                if allowed:
                    attempts.append(now)
            if not allowed:
                await JSONResponse(
                    {"detail": "Too many account requests. Try again shortly."},
                    status_code=429,
                    headers={"Retry-After": "60", "Cache-Control": "no-store"},
                )(scope, receive, send)
                return

        received = 0

        async def limited_receive():
            nonlocal received
            message = await receive()
            received += len(message.get("body", b""))
            if received > limit:
                raise HTTPException(413, "Request body is too large.")
            return message

        await self.app(scope, limited_receive, send)
