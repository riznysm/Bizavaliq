FROM python:3.14-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

COPY requirements.runtime.txt .

RUN python -m pip install \
    --no-cache-dir \
    -r requirements.runtime.txt

COPY backend/ ./backend/

RUN python -m backend.ml.prepare_sales_data

RUN useradd --create-home appuser \
    && chown -R appuser:appuser /app

USER appuser

EXPOSE 8000

CMD ["python", "-m", "uvicorn", "backend.rag_api:app", "--host", "0.0.0.0", "--port", "8000"]