FROM node:24-bookworm-slim AS frontend
WORKDIR /ui
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build

FROM python:3.14-slim AS runtime
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    OPENBLAS_NUM_THREADS=1 \
    OMP_NUM_THREADS=1 \
    BIZAVALIQ_FRONTEND_DIR=/app/frontend/dist

WORKDIR /app
COPY requirements.runtime.txt .
RUN python -m pip install --no-cache-dir -r requirements.runtime.txt
COPY backend/ ./backend/
COPY database/ ./database/
COPY --from=frontend /ui/dist ./frontend/dist/
RUN mkdir -p /app/data && chown 10001 /app/data
USER 10001
RUN python -m backend.ml.prepare_sales_data

EXPOSE 8000
CMD ["sh", "-c", "exec python -m uvicorn backend.rag_api:app --host 0.0.0.0 --port \"${PORT:-8000}\" --limit-concurrency 12 --no-access-log"]
