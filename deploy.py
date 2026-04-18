# backend/docker-compose.yml
version: '3.8'

services:
  postgres:
    image: postgres:15
    environment:
      POSTGRES_USER: spectra
      POSTGRES_PASSWORD: secure_password
      POSTGRES_DB: spectra_ai
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"

  api:
    build: .
    ports:
      - "8000:8000"
    depends_on:
      - postgres
      - redis
    environment:
      DATABASE_URL: postgresql://spectra:secure_password@postgres:5432/spectra_ai
      REDIS_URL: redis://redis:6379
    volumes:
      - ./models:/app/models
    command: uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

  worker:
    build: .
    depends_on:
      - postgres
      - redis
    command: celery -A app.core.celery_worker worker --loglevel=info

volumes:
  postgres_data: