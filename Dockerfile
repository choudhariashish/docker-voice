FROM ubuntu:22.04

# Prevent interactive prompts during installation
ENV DEBIAN_FRONTEND=noninteractive

# Install system dependencies
RUN apt-get update && apt-get install -y \
    python3 \
    python3-pip \
    ffmpeg \
    && rm -rf /var/lib/apt/lists/*

# Upgrade pip
RUN pip3 install --upgrade pip

# Install Whisper and web framework dependencies
RUN pip3 install \
    faster-whisper \
    fastapi \
    uvicorn[standard] \
    python-multipart \
    numpy \
    torch

# Set working directory
WORKDIR /app

# Copy application files
COPY app.py /app/
COPY . /app/

# Create temp directory for uploaded files
RUN mkdir -p /app/temp

# Expose port for API
EXPOSE 8000

# Run the FastAPI server
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]
