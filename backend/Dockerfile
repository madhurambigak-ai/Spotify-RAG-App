
FROM python:3.11-slim

WORKDIR /app

# Upgrade pip
RUN python -m pip install --upgrade pip setuptools wheel

# Copy requirements
COPY requirements.txt .

# Install dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application files
COPY backend-code.py .
COPY spotify_web_app_architecture.pdf .

EXPOSE 8000

CMD ["uvicorn", "backend-code:app", "--host", "0.0.0.0", "--port", "8000"]
