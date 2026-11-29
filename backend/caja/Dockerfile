# Realizado con IA y revisado por David Larriva
FROM python:3.14.5-slim

ENV PYTHONUNBUFFERED=1
WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

RUN useradd --system app

COPY backend/__init__.py backend/
COPY backend/kafka backend/kafka
COPY backend/grpc backend/grpc
COPY contracts contracts
COPY backend/caja backend/caja

USER app
ENV UVICORN_HOST=0.0.0.0 UVICORN_PORT=8001
EXPOSE 8001 50051
CMD ["uvicorn", "backend.caja.main:app"]
