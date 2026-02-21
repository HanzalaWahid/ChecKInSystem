# Attendance System - Application README

## Overview

This is the containerized Attendance System MVP, designed to run on Raspberry Pi 5 with NFC, camera, and fullscreen Pygame UI.

### Features

- **NFC Card Reading**: Reads card UID via ACS ACR1252U USB reader
- **Camera Capture**: Captures verification photo via Logitech C500 webcam
- **Fullscreen UI**: Pygame-based kiosk mode (1024x600) with animations
- **Comprehensive Logging**: Debug logs to `/app/logs/debug.log` for remote troubleshooting
- **Attendance Records**: Logs all scans to `/app/records/attendance.log`
- **Photo Archive**: Stores captured photos in `/app/photos/`

---

## Project Structure

```
app/
├── app.py                 # Main application (NFC + camera + Pygame UI)
├── requirements.txt       # Python dependencies
├── Dockerfile             # ARM64 Docker image definition
├── docker-compose.yml     # Container orchestration & hardware passthrough
├── README.md              # This file
├── logs/                  # Application debug logs (created at runtime)
├── photos/                # Captured attendance photos (created at runtime)
└── records/               # Attendance records log (created at runtime)
```

---

## Dependencies

### Python Packages

- **pygame 2.5.2** — Fullscreen kiosk UI
- **opencv-python 4.9.0** — Camera frame capture
- **nfcpy 1.0.4** — NFC card reading
- **Pillow 10.1.0** — Image processing
- **pyserial 3.5** — Serial communication (optional)

### System Libraries (in Docker)

- SDL2 libraries (Pygame backend)
- OpenCV system libraries
- PCSC libraries (NFC support)
- USB libraries

---

## Hardware Requirements

- **Raspberry Pi 5** (8GB recommended)
- **NFC Reader**: ACS ACR1252U (USB)
- **Camera**: Logitech C500 (USB / UVC)
- **Display**: 7-inch HDMI screen (1024x600)
- **Connectivity**: Ethernet or WiFi

---

## Build & Run

### Option A: Docker Compose (Recommended)

From the parent directory (where `docker-compose.yml` is):

```bash
# Build and start the container
docker compose up -d --build

# View logs
docker logs -f checkin-system

# Stop the container
docker stop checkin-system

# Remove the container
docker compose down
```

### Option B: Manual Docker Build

```bash
# Build the image
docker build -t checkin-system:latest .

# Run the container
docker run -d \
  --name checkin-system \
  --restart always \
  --device /dev/video0:/dev/video0 \
  --device /dev/bus/usb:/dev/bus/usb \
  --device /dev/fb0:/dev/fb0 \
  --device /dev/input:/dev/input \
  -v $(pwd)/logs:/app/logs \
  -v $(pwd)/photos:/app/photos \
  -v $(pwd)/records:/app/records \
  --privileged \
  --network host \
  checkin-system:latest
```

---

## Application Flow

1. **Power On** → Container starts, Pygame UI initializes
2. **Ready Screen** → Shows "System Ready / Scan Card" with blinking indicator
3. **NFC Tap** → Reads card UID, shows "Processing..." animation
4. **Camera Capture** → Captures verification photo
5. **Photo Display** → Shows captured photo fullscreen for 5 seconds with countdown
6. **Save & Log** → Photo saved to `/app/photos/`, attendance logged to `/app/records/attendance.log`
7. **Return to Ready** → Back to step 2

---

## Logs & Troubleshooting

### Debug Log

All events (hardware detection, NFC reads, camera frames, errors) are logged to:

```
/app/logs/debug.log
```

**View logs inside container:**

```bash
docker exec checkin-system tail -f /app/logs/debug.log
```

**View logs from host:**

```bash
docker logs checkin-system
# OR
cat logs/debug.log
```

### Attendance Records

All successful scans are logged to:

```
/app/records/attendance.log
```

**Format:**

```
2026-02-20T10:30:45.123456 | Card: A1B2C3D4E5F6 | Photo: /app/photos/attendance_A1B2C3D4E5F6_20260220_103045.jpg
```

### Photos Archive

Captured photos are saved to:

```
/app/photos/attendance_<UID>_<TIMESTAMP>.jpg
```

---

## Hardware Troubleshooting

### Camera Not Detected

```bash
# Check if device exists
docker exec checkin-system ls -la /dev/video0

# Check OpenCV can access it
docker exec checkin-system python3 -c "import cv2; cap = cv2.VideoCapture(0); print('✓ Camera OK' if cap.isOpened() else '✗ Camera failed')"

# View logs for details
docker exec checkin-system grep "Camera" /app/logs/debug.log
```

### NFC Reader Not Detected

```bash
# Check if USB device is visible
docker exec checkin-system lsusb

# Check NFC library
docker exec checkin-system python3 -c "import nfc; print('✓ nfcpy OK')"

# View logs for details
docker exec checkin-system grep "NFC" /app/logs/debug.log
```

### Display/Touchscreen Issues

```bash
# Check framebuffer
docker exec checkin-system ls -la /dev/fb0

# Check input devices
docker exec checkin-system ls -la /dev/input/

# Verify Pygame can initialize
docker exec checkin-system python3 -c "import pygame; pygame.init(); print('✓ Pygame OK')"
```

---

## Container Management

### Restart Container

```bash
docker restart checkin-system
```

### View Resource Usage

```bash
docker stats checkin-system
```

### Stop & Remove

```bash
docker stop checkin-system
docker rm checkin-system
```

### Rebuild After Code Changes

```bash
docker compose up -d --build
```

---

## Customization

### Change Screen Resolution

Edit `AttendanceUI` in `app.py`:

```python
SCREEN_WIDTH = 1024   # Change to desired width
SCREEN_HEIGHT = 600   # Change to desired height
```

### Adjust Photo Display Duration

Edit `draw_photo_screen` method in `app.py`:

```python
while time.time() - start_time < 5:  # Change 5 to desired seconds
```

### Enable Fallback/Simulation Mode

The app includes built-in simulation for testing without hardware:

- **No NFC reader**: Generates random card UIDs
- **No camera**: Displays placeholder frame with text

View logs to confirm which mode is running.

---

## Production Notes

- **Auto-restart**: Set in docker-compose.yml with `restart: always`
- **Log rotation**: Docker uses JSON logging with max 50MB files, keeps 3 files
- **Photo storage**: Ensure `/app/photos/` has sufficient disk space
- **Memory**: Typical usage ~200-300MB; adjust `mem_limit` if needed
- **Security**: Use `--read-only` filesystem in production (mount volumes as RW)

---

## Support

For remote debugging:

1. Check `/app/logs/debug.log` for all events
2. Run `docker logs checkin-system` for container output
3. SSH into Pi to verify hardware connections
4. Use `docker exec` commands to inspect container state

---

## License

Internal use only.
