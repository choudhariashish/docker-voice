#!/bin/bash

# Docker Installation Script for Ubuntu
# This script installs Docker Engine, Docker CLI, and Docker Compose

set -e  # Exit on any error

echo "========================================"
echo "Docker Installation Script for Ubuntu"
echo "========================================"
echo ""

# Check if running on Ubuntu
if [ ! -f /etc/lsb-release ]; then
    echo "Error: This script is designed for Ubuntu systems."
    exit 1
fi

# Update package index and install prerequisites
echo "[1/7] Updating package index and installing prerequisites..."
sudo apt-get update
sudo apt-get install -y ca-certificates curl gnupg lsb-release

# Add Docker's official GPG key
echo "[2/7] Adding Docker's official GPG key..."
sudo install -m 0755 -d /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /etc/apt/keyrings/docker.gpg
sudo chmod a+r /etc/apt/keyrings/docker.gpg

# Set up the Docker repository
echo "[3/7] Setting up Docker repository..."
echo \
  "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] https://download.docker.com/linux/ubuntu \
  $(lsb_release -cs) stable" | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null

# Install Docker Engine, CLI, containerd, and Docker Compose
echo "[4/7] Installing Docker Engine, CLI, and Docker Compose..."
sudo apt-get update
sudo apt-get install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin

# Start and enable Docker service
echo "[5/7] Starting Docker service..."
sudo systemctl start docker
sudo systemctl enable docker

# Add current user to docker group
echo "[6/7] Adding user '$USER' to docker group..."
sudo usermod -aG docker $USER

# Verify installation
echo "[7/7] Verifying installation..."
echo ""
docker --version
docker compose version

echo ""
echo "========================================"
echo "✓ Docker installation completed!"
echo "========================================"
echo ""
echo "IMPORTANT: You need to log out and log back in (or restart)"
echo "for the docker group changes to take effect."
echo ""
echo "After logging back in, test with:"
echo "  docker run hello-world"
echo ""
echo "To apply changes without logging out, run:"
echo "  newgrp docker"
echo ""
