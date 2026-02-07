FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    curl \
    unzip \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first for better caching
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Set environment variables
ENV PYTHONUNBUFFERED=1
ENV REFLEX_ENV_MODE=prod

# Expose port (Cloud Run will set PORT env var)
EXPOSE 8080

# Run the backend
CMD ["sh", "-c", "python -m reflex run --env prod --backend-only --backend-host 0.0.0.0 --backend-port ${PORT:-8080}"]
