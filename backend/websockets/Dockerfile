# Realizado con IA y revisado por David Larriva
FROM python:3.14.5-slim

ENV PYTHONUNBUFFERED=1
WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

RUN useradd --system app

COPY backend/__init__.py backend/
COPY backend/kafka backend/kafka
COPY backend/websockets backend/websockets

USER app
EXPOSE 8765
CMD ["python", "-m", "backend.websockets.servidor"]
