# Realizado con IA y revisado por David Larriva
FROM python:3.14.5-slim

ENV PYTHONUNBUFFERED=1
WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

RUN useradd --system app

COPY backend/__init__.py backend/
COPY backend/kafka backend/kafka
COPY backend/estadisticas backend/estadisticas

USER app
EXPOSE 8002
CMD ["python", "-m", "backend.estadisticas.main"]
