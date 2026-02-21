# Raspberry Pi 5 / ARM64 compatible
FROM python:3.11-slim-bookworm

# Environment variables
ENV PYTHONUNBUFFERED=1 \
    PYGAME_HIDE_SUPPORT_PROMPT=1 \
    SDL_VIDEODRIVER=fbcon \
    SDL_FBDEV=/dev/fb0

# Install system dependencies (BOOKWORM SAFE)
RUN apt-get update && apt-get install -y \
    bash \
    libopencv-dev \
    libsdl2-dev \
    libsdl2-image-dev \
    libsdl2-mixer-dev \
    libsdl2-ttf-dev \
    libpng-dev \
    libjpeg-dev \
    libtiff-dev \
    libfreetype6-dev \
    libharfbuzz0b \
    libwebp7 \
    libatlas-base-dev \
    libhdf5-dev \
    pcscd \
    libpcsclite-dev \
    libusb-dev \
    pkg-config \
    git \
    curl \
    wget \
    && rm -rf /var/lib/apt/lists/*

# App directory
WORKDIR /app

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY app.py .

# Create required directories
RUN mkdir -p /app/logs /app/photos /app/records /app/assets

# Startup script (Docker-correct heredoc)
RUN cat <<'EOF' > /app/start.sh && chmod +x /app/start.sh
#!/bin/sh
set -e

echo "================================"
echo "Attendance System Starting"
echo "================================"
echo "$(date)"

echo "Python version:"
python3 --version

echo "Checking libraries..."
python3 - <<'PYCODE'
import cv2
import pygame
import nfc
print("✓ Modules loaded")

cap = cv2.VideoCapture(0)
if cap.isOpened():
    print("✓ Camera detected")
    cap.release()
else:
    print("⚠ Camera not detected")
PYCODE

echo "Starting application..."
exec python3 /app/app.py
EOF

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python3 -c "import cv2, pygame, nfc; print('OK')" || exit 1

# Run app
CMD ["/app/start.sh"]