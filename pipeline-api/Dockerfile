# This assumes your Week 3 requirements file contains the dependencies needed by app/main.py, 
# including FastAPI and Uvicorn. The requirements*.txt instruction also includes any other 
# requirements files referenced from it.

FROM python:3.11-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

COPY requirements*.txt ./

RUN python -m pip install --no-cache-dir -r requirements-week3.txt

COPY app/ ./app/

COPY data/processed/ab_effect_estimate.csv ./data/processed/ab_effect_estimate.csv

RUN useradd --create-home --uid 10001 appuser

USER appuser

EXPOSE 8000

CMD ["python", "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]