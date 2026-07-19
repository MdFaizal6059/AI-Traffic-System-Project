# Use official python:3.11-slim as base image
FROM python:3.11-slim

# Set environment variables for Python and Gradio
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=7860 \
    GRADIO_SERVER_NAME="0.0.0.0"

# Set working directory inside the container
WORKDIR /usr/src/app

# Install system dependencies (curl is useful for container health checks)
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements.txt first to leverage Docker build cache
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the application files
COPY . .

# Expose the port Gradio runs on
EXPOSE 7860

# Define the command to run the Gradio application
CMD ["python", "-m", "app.main"]
