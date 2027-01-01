# Dockerfile for taskmanager Flask app
FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
CMD ["sh", "-c", "gunicorn \"taskmanager:create_app('production')\" --bind 0.0.0.0:${PORT:-8000}"]
