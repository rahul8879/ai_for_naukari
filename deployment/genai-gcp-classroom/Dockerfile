# Linux Python runtime
FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
WORKDIR /app
# Install dependencies first to reuse the cached layer.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
# Copy only the application.
COPY app/ ./app/
ENV APP_VERSION=1.0.0
ENV PORT=8080
EXPOSE 8080
# Do not execute the application as root.
RUN useradd --create-home appuser
USER appuser
CMD ["sh", "-c", "exec uvicorn app.main:app --host 0.0.0.0 --port ${PORT}"]
