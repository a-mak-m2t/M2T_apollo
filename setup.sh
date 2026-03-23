#!/bin/bash

# Stop execution if an error occurs
set -e

# Configuration
IMAGE_PYTORCH="wheelos/apollo-hk:pytorch"
IMAGE_SCI="wheelos/apollo-hk:sci"

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${YELLOW}Starting setup process for Apollo HK...${NC}"

# ---------------------------------------------------------
# 1. PRE-FLIGHT CHECKS
# ---------------------------------------------------------

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "Error: docker is not installed."
    exit 1
fi

# ---------------------------------------------------------
# 2. DOCKER IMAGES
# ---------------------------------------------------------
echo -e "\n${YELLOW}--- Step 1: Pulling Docker Images ---${NC}"

# Note: If the images are private, ensure you run 'docker login' first
echo "Pulling image: $IMAGE_PYTORCH"
docker pull "$IMAGE_PYTORCH"

echo "Pulling image: $IMAGE_SCI"
docker pull "$IMAGE_SCI"

echo -e "${GREEN}Docker images pulled successfully.${NC}"

# ---------------------------------------------------------
# COMPLETION
# ---------------------------------------------------------
echo -e "\n${GREEN}Setup finished successfully!${NC}"
echo "Images ready:"
docker images | grep "wheelos/apollo-hk"
