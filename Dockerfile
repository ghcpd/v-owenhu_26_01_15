# Dockerfile for Secure Audit Tool
# Base image: Python 3.11 (latest stable with security updates)
FROM python:3.11-slim

# Set metadata
LABEL maintainer="Security Team"
LABEL description="Secure Audit Tool with hardened dependencies"
LABEL version="1.0.0"

# Set working directory
WORKDIR /app

# Install system dependencies (minimal for security)
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first for layer caching
COPY requirements.txt .

# Install Python dependencies with security flags
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Copy application files
COPY input.py .
COPY input_backup.py .

# Create directory for test data
RUN mkdir -p ./local_data

# Create non-root user for security
RUN useradd -m -u 1000 appuser && \
    chown -R appuser:appuser /app

# Switch to non-root user
USER appuser

# Set Python to run in unbuffered mode for better logging
ENV PYTHONUNBUFFERED=1

# Default command
CMD ["python", "input.py"]
