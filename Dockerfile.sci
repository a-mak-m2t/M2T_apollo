# Dockerfile.sci
# Base image with a stable Python version
FROM python:3.11-slim-bookworm

# Set the working directory inside the container
WORKDIR /app

# Prevent interactive prompts during package installation
ENV DEBIAN_FRONTEND=noninteractive

# --- ALIYUN MIRROR CONFIGURATION (APT) ---
# Replaces default Debian sources with Aliyun for better stability
# RUN sed -i 's/deb.debian.org/mirrors.aliyun.com/g' /etc/apt/sources.list.d/debian.sources && \
#     sed -i 's/security.debian.org/mirrors.aliyun.com/g' /etc/apt/sources.list.d/debian.sources

# Update package lists and install pre-compiled system packages
# Added --fix-missing to handle potential fetch glitches
RUN apt-get update && apt-get install -y --fix-missing \
    build-essential \
    python3-pyqt5 \
    python3-tk \
    && rm -rf /var/lib/apt/lists/*

# Add the system's dist-packages directory to Python's search path
# Handles the case where PYTHONPATH is not yet set
ENV PYTHONPATH="${PYTHONPATH}:/usr/lib/python3/dist-packages"

# Copy the requirements file
COPY requirements-sci.txt ./requirements.txt

# --- ALIYUN MIRROR CONFIGURATION (PIP) ---
RUN pip config set global.index-url https://mirrors.aliyun.com/pypi/simple/

# Install the remaining Python packages from pip
RUN pip install --no-cache-dir -r requirements.txt
