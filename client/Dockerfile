FROM python:3.9-slim

WORKDIR /app

# Install required dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Create directory with proper permissions
RUN mkdir -p /app && chmod 777 /app

# Copy application code
COPY . .

# Ensure non-root user can access files
RUN chmod -R 755 /app

CMD ["python", "client.py"]
