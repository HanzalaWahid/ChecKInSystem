# Testing on Windows Docker

This guide explains how to test the containerized Attendance System on Windows using Docker Desktop.

## ⚠️ Important Notes

**Windows Docker Limitations:**
- No direct hardware passthrough (`/dev/video0`, `/dev/bus/usb`)
- Cannot access physical camera or NFC reader from Windows Docker
- **Solution**: Use the **TEST MODE** with simulated hardware

**What You'll Test:**
- ✅ Pygame UI (windowed display)
- ✅ Application logic flow (ready → processing → photo → log)
- ✅ File I/O (logs, photos, records saved to disk)
- ✅ Simulated hardware (fake NFC reads, generated camera frames)
- ❌ Real hardware (not possible on Windows Docker)

---

## Prerequisites

1. **Docker Desktop for Windows** installed and running
2. **Project folder** `CheckInSystem-Pi5/app/` available locally
3. **PowerShell** or **Command Prompt**

---

## Quick Test (Windows Docker)

### Step 1: Build the Test Image

Open PowerShell in the `CheckInSystem-Pi5/app/` directory:

```powershell
cd C:\path\to\CheckInSystem-Pi5\app
docker build -f Dockerfile.test -t checkin-system-test:latest .
```

**Expected output:**
```
Successfully tagged checkin-system-test:latest
```

### Step 2: Run the Test Container

```powershell
docker run -it `
  --name checkin-system-test `
  -v ${PWD}/logs:/app/logs `
  -v ${PWD}/photos:/app/photos `
  -v ${PWD}/records:/app/records `
  -e TEST_MODE=1 `
  -e DISPLAY_MODE=windowed `
  checkin-system-test:latest
```

**Expected behavior:**
- Logs appear in PowerShell showing hardware detection (simulated)
- Application starts and enters main loop
- Simulated card scans happen automatically every few seconds
- Photos are generated and saved to `./photos/`
- Attendance records are written to `./records/attendance.log`
- Logs are written to `./logs/debug.log`

### Step 3: View Output Files

In a **separate PowerShell window**, check the generated files:

```powershell
# View debug log (live)
Get-Content .\logs\debug.log -Wait

# View attendance records
Get-Content .\records\attendance.log

# List captured photos
ls .\photos\
```

### Step 4: Stop the Container

In PowerShell, press `Ctrl+C` to stop, then:

```powershell
docker rm checkin-system-test
```

---

## Docker Compose Test (Alternative)

If you prefer using Docker Compose:

### Step 1: Run with Docker Compose

```powershell
cd C:\path\to\CheckInSystem-Pi5\app
docker compose -f docker-compose.test.yml up --build
```

### Step 2: View Logs

In another PowerShell window:

```powershell
docker compose -f docker-compose.test.yml logs -f
```

### Step 3: Stop

Press `Ctrl+C`, then:

```powershell
docker compose -f docker-compose.test.yml down
```

---

## Expected Test Output

### PowerShell Console Output

```
================================
Attendance System - TEST MODE
================================
2026-02-20 15:30:45,123

Environment:
  TEST_MODE=1
  DISPLAY_MODE=windowed

Checking Python modules...
✓ All modules imported

Starting test application...
This will run with SIMULATED hardware.

================================================================================
2026-02-20 15:30:50.123456 [INFO] __main__: ================================================================================
2026-02-20 15:30:50.234567 [INFO] __main__: ATTENDANCE SYSTEM STARTED (TEST MODE)
2026-02-20 15:30:50.345678 [INFO] __main__: TEST_MODE: True
2026-02-20 15:30:50.456789 [INFO] __main__: DISPLAY_MODE: windowed
2026-02-20 15:30:50.567890 [INFO] __main__: ✓ Camera detected (SIMULATED): 1024x600 @ 30fps
2026-02-20 15:30:50.678901 [INFO] __main__: ✓ NFC reader detected (SIMULATED): ACS ACR1252U
2026-02-20 15:30:50.789012 [INFO] __main__: ✓ Pygame UI initialized
2026-02-20 15:30:52.890123 [INFO] __main__: Showing ready screen...
2026-02-20 15:30:53.901234 [INFO] __main__: Waiting for NFC card...
2026-02-20 15:30:54.012345 [INFO] __main__: ✓ Card read (simulated): A1B2C3D4E5F6
2026-02-20 15:30:54.123456 [INFO] __main__: Card detected: A1B2C3D4E5F6
2026-02-20 15:30:54.234567 [INFO] __main__: Capturing photo...
2026-02-20 15:30:54.345678 [INFO] __main__: ✓ Frame captured (simulated): (600, 1024, 3)
2026-02-20 15:30:54.456789 [INFO] __main__: Displaying photo...
2026-02-20 15:30:59.567890 [INFO] __main__: ✓ Photo display completed
2026-02-20 15:30:59.678901 [INFO] __main__: ✓ Photo saved: /app/photos/attendance_A1B2C3D4E5F6_20260220_153059.jpg
2026-02-20 15:30:59.789012 [INFO] __main__: ✓ Attendance logged: A1B2C3D4E5F6
2026-02-20 15:30:59.890123 [INFO] __main__: ✓ Attendance process complete for A1B2C3D4E5F6
2026-02-20 15:31:00.901234 [INFO] __main__: Scan cycle 1 complete. Waiting...
```

### Attendance Log (`./records/attendance.log`)

```
2026-02-20T15:30:59.890123 | Card: A1B2C3D4E5F6 | Photo: /app/photos/attendance_A1B2C3D4E5F6_20260220_153059.jpg
2026-02-20T15:31:06.123456 | Card: D4E5F6A1B2C3 | Photo: /app/photos/attendance_D4E5F6A1B2C3_20260220_153106.jpg
```

### Photos Generated

```
./photos/attendance_A1B2C3D4E5F6_20260220_153059.jpg  (colorful test frame with timestamp)
./photos/attendance_D4E5F6A1B2C3_20260220_153106.jpg  (another test frame)
```

### Debug Log (`./logs/debug.log`)

Comprehensive log of all events, errors, and hardware detection.

---

## Troubleshooting

### Container Won't Build

**Error:** `failed to solve with frontend dockerfile.v0`

**Solution:**
```powershell
# Make sure Docker Desktop is running
# Try building again with explicit build context
docker build -f Dockerfile.test -t checkin-system-test:latest .
```

### Container Exits Immediately

**Check logs:**
```powershell
docker logs checkin-system-test
```

**Common causes:**
- Python import error (pygame, cv2 not installed)
- File permission issue in volumes

**Solution:**
```powershell
# Rebuild with fresh cache
docker build --no-cache -f Dockerfile.test -t checkin-system-test:latest .
docker run -it --name checkin-system-test ...
```

### Volumes Not Syncing

**Issue:** Files created in container don't appear on Windows

**Solution:**
```powershell
# Ensure absolute paths in volume mounts
docker run -it `
  --name checkin-system-test `
  -v "C:\full\path\to\CheckInSystem-Pi5\app\logs:/app/logs" `
  -v "C:\full\path\to\CheckInSystem-Pi5\app\photos:/app/photos" `
  -v "C:\full\path\to\CheckInSystem-Pi5\app\records:/app/records" `
  checkin-system-test:latest
```

### High CPU Usage

**Cause:** Pygame/OpenCV rendering loop

**Solution:** This is normal for a fullscreen app. CPU usage will drop when container stops.

---

## Next Steps: Real Hardware (Raspberry Pi)

Once the test passes on Windows, deploy to Raspberry Pi:

1. Use the original `Dockerfile` (not `.test`)
2. Use the original `docker-compose.yml` (not `.test.yml`)
3. Use the original `app.py` (not `app.test.py`)
4. Follow **`DEPLOYMENT.md`** for Pi setup

On Raspberry Pi, the system will:
- ✅ Auto-detect real camera at `/dev/video0`
- ✅ Auto-detect real NFC reader at `/dev/bus/usb`
- ✅ Use fullscreen Pygame mode
- ✅ Capture real photos and NFC UIDs
- ✅ Log everything to files for remote troubleshooting

---

## Summary

| Aspect | Windows Docker | Raspberry Pi Docker |
|--------|----------------|-------------------|
| **Hardware** | Simulated | Real |
| **Camera** | Generated frames | Real camera (/dev/video0) |
| **NFC** | Fake UIDs | Real reader (/dev/bus/usb) |
| **Display** | Windowed Pygame | Fullscreen kiosk |
| **Files** | Local volumes | Local volumes |
| **Logs** | Accessible | Accessible via SSH |
| **Use** | Development/Testing | Production |

---

## Files Included

- **`Dockerfile.test`** — Test image (lighter dependencies)
- **`docker-compose.test.yml`** — Test compose config
- **`app.test.py`** — Test app with simulated hardware
- **`TESTING.md`** — This guide

---

## Support

If the test container doesn't work:

1. Check PowerShell output for errors
2. Review `./logs/debug.log` for details
3. Verify Docker Desktop is running
4. Try rebuilding: `docker build --no-cache ...`
5. Check Windows firewall isn't blocking Docker
