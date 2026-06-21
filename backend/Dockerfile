FROM python:3.11-slim

WORKDIR /app

# Install system dependencies (including Docker CLI)
RUN apt-get update && apt-get install -y \
    gcc \
    postgresql-client \
    docker.io \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Run Uvicorn
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]