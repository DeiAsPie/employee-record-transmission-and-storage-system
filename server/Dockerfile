FROM python:3.9-slim

WORKDIR /app

# Install required dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
RUN pip install --no-cache-dir email-validator
RUN pip install --no-cache-dir cryptography
RUN pip install --no-cache-dir "pydantic[email]"
# Remove this line as it's now in requirements.txt
# RUN pip install --no-cache-dir python-multipart

# Create frontend directory
RUN mkdir -p /app/frontend

# Install curl for healthcheck
RUN apt-get update && apt-get install -y curl && rm -rf /var/lib/apt/lists/*

# Copy application code
COPY . .

CMD ["uvicorn", "server:app", "--host", "0.0.0.0", "--port", "8000"]
