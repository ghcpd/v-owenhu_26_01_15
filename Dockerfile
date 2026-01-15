# Secure Audit Tool - Docker Environment
# Multi-stage build for security testing

FROM python:3.11-slim as base

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

# Create non-root user for security
RUN groupadd --gid 1000 appgroup && \
    useradd --uid 1000 --gid appgroup --shell /bin/bash --create-home appuser

WORKDIR /app

# Copy requirements first for better caching
COPY requirements.txt requirements_insecure.txt ./

# Install secure dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application files
COPY input.py input_backup.py auto_test.py ./
COPY report.json README.md ./

# Create logs directory
RUN mkdir -p logs && chown -R appuser:appgroup /app

# Switch to non-root user
USER appuser

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "import input; print('OK')" || exit 1

# Default command runs the auto test
CMD ["python", "auto_test.py"]

# Build stage for testing insecure dependencies (isolated)
FROM python:3.11-slim as insecure-test

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY requirements_insecure.txt ./
RUN pip install --no-cache-dir -r requirements_insecure.txt

COPY input_backup.py ./

# This stage is intentionally kept separate and should NOT be used in production
CMD ["python", "-c", "import input_backup; print('Insecure test environment ready')"]
