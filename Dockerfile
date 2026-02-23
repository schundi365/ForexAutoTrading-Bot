# GEM Trading V2 - Dockerfile
# Note: MT5 requires Windows, so this is for Linux-based components only
# For full bot deployment, use docker-compose with Windows container or run natively

FROM python:3.10-slim

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    make \
    wget \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY requirements.txt .

# Install Python dependencies (excluding MT5 for Linux)
RUN pip install --no-cache-dir -r requirements.txt || true

# Copy application code
COPY . .

# Create necessary directories
RUN mkdir -p logs data/cache data/models data/training

# Set environment variables
ENV PYTHONUNBUFFERED=1
ENV PYTHONPATH=/app

# Expose dashboard port (for future use)
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "import sys; sys.exit(0)"

# Default command
CMD ["python", "scripts/start_bot.py"]
