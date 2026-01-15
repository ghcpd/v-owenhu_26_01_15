# Secure, minimal Python runtime
FROM python:3.12-slim

# Install build deps for cryptography (wheels often suffice, but keep minimal)
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
       build-essential \
       libssl-dev \
       libffi-dev \
       ca-certificates \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Copy requirements separately to leverage Docker layer caching
COPY requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# Add a non-root user for runtime
RUN useradd -m appuser
USER appuser

COPY . /app

# Default command runs the secured script
CMD ["python", "input.py"]
