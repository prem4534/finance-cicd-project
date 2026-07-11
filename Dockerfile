FROM python:3.13-slim

# Set working directory
WORKDIR /app

# Install dependencies first (layer cache)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Railway injects PORT env var; fall back to 8000 for local Docker
ENV PORT=8000

EXPOSE 8000

# Use shell form so $PORT is expanded at runtime
CMD uvicorn agent.main:app --host 0.0.0.0 --port $PORT

