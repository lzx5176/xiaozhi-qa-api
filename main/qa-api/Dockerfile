FROM python:3.10-slim

RUN apt-get update && apt-get install -y --no-install-recommends ffmpeg \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY main/xiaozhi-server/requirements.txt /app/xiaozhi-server/requirements.txt
COPY main/qa-api/requirements.txt /app/qa-api/requirements.txt

RUN pip install --no-cache-dir -r /app/xiaozhi-server/requirements.txt \
    && pip install --no-cache-dir -r /app/qa-api/requirements.txt

COPY main/xiaozhi-server/ /app/xiaozhi-server/
COPY main/qa-api/ /app/qa-api/

WORKDIR /app/qa-api

EXPOSE 8080

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8080"]
