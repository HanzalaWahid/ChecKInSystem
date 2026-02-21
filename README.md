# Attendance System - Raspberry Pi 5 Remote Deployment

This repository contains the complete "snoop-proof" containerized Attendance System MVP designed for remote deployment on Raspberry Pi 5.

## 📦 Repository Structure

```
CheckInSystem-Pi5/
├── setup.sh                 # 1-click Docker installation script (run first)
├── DEPLOYMENT.md            # Complete deployment & troubleshooting guide
├── README.md                # This file
└── app/
    ├── app.py               # Main attendance system application
    ├── requirements.txt     # Python dependencies
    ├── Dockerfile           # ARM64 Docker image definition
    ├── docker-compose.yml   # Container orchestration & hardware passthrough
    ├── README.md            # Application documentation
    ├── .dockerignore        # Files to exclude from Docker build
    └── .gitignore           # Git ignore rules
```

## 🚀 Quick Start (Remote Pi Setup)

### Step 1: Prepare the Pi (First Time Only)

SSH into your Raspberry Pi and run the setup script:

```bash
# Transfer setup script to Pi
scp ./setup.sh pi@raspberrypi.local:/home/pi/

# SSH and run setup
ssh pi@raspberrypi.local
sudo chmod +x ~/setup.sh
sudo ~/setup.sh
```

This installs Docker Engine and Docker Compose plugin. Logs go to `/var/log/checkin_setup.log`.

### Step 2: Deploy the Application

Transfer the `app` folder to the Pi and start the container:

```bash
# Transfer entire project
scp -r ./app pi@raspberrypi.local:/home/pi/checkin-system

# SSH into Pi
ssh pi@raspberrypi.local

# Start the application
cd /home/pi/checkin-system
docker compose up -d --build
```

The system will:
- Build the Docker image
- Mount hardware (`/dev/video0`, `/dev/bus/usb`)
- Start in fullscreen kiosk mode
- Auto-restart on reboot or failure

### Step 3: Validate & Monitor

```bash
# Check container status
docker ps

# View application logs
docker logs -f checkin-system

# Check hardware detection
docker logs checkin-system | grep "Hardware\|Camera\|NFC"

# View debug log (inside container)
docker exec checkin-system tail -f /app/logs/debug.log
```

---

## 📋 System Architecture

```
┌─────────────────────────────────────────────────────────┐
│           Docker Container (Raspberry Pi 5)            │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  ┌──────────────┐    ┌──────────────┐                 │
│  │  Pygame UI   │    │  OpenCV      │                 │
│  │ Fullscreen   │    │  Camera Grab │                 │
│  │ (1024x600)   │    │  & Photo     │                 │
│  └──────────────┘    │  Save        │                 │
│         ↓            └──────────────┘                 │
│         ↓                    ↓                         │
│  ┌──────────────────────────────────┐               │
│  │   NFC Reader (nfcpy)             │               │
│  │   Card UID → Attendance Log      │               │
│  └──────────────────────────────────┘               │
│         ↓            ↓              ↓                 │
│    /dev/video0  /dev/bus/usb   /dev/fb0             │
│    (Camera)     (NFC Reader)    (Display)            │
│                                                      │
└─────────────────────────────────────────────────────────┘
         ↓
      Host Volumes
      /app/logs/ — Debug logs
      /app/photos/ — Captured photos
      /app/records/ — Attendance records
```

---

## 🔧 Hardware Requirements

| Component | Model | Interface |
|-----------|-------|-----------|
| **Controller** | Raspberry Pi 5 (8GB) | N/A |
| **NFC Reader** | ACS ACR1252U | USB |
| **Camera** | Logitech C500 Webcam | USB / UVC |
| **Display** | 7-inch HDMI Touchscreen | HDMI + USB (touch) |
| **Network** | Ethernet/WiFi | For SSH access |

---

## 📱 User Flow

| Step | Trigger | UI Response |
|------|---------|-------------|
| 1 | **Power On** | Container auto-starts; shows "System Ready / Scan Card" |
| 2 | **NFC Tap** | Reads card UID instantly; shows "Processing..." animation |
| 3 | **Camera Trigger** | Captures verification photo |
| 4 | **Photo Display** | Shows photo fullscreen for 5 seconds with countdown |
| 5 | **Timeout** | Saves photo to `/app/photos/`, logs to `/app/records/attendance.log` |
| 6 | **Return to Ready** | Back to Step 1 |

---

## 🐛 Troubleshooting

### Container Won't Start

```bash
# Check Docker service
systemctl status docker

# View container logs
docker logs checkin-system

# Rebuild image
docker compose down
docker compose up -d --build
```

### Camera Not Detected

```bash
# Verify device exists
ls -la /dev/video0

# Check inside container
docker exec checkin-system ls -la /dev/video0
```

### NFC Reader Issues

```bash
# List USB devices
lsusb

# Check inside container
docker exec checkin-system lsusb | grep -i acs
```

### Display/Touchscreen Not Responding

```bash
# Check framebuffer
ls -la /dev/fb0

# Verify Pygame initialization
docker exec checkin-system python3 -c "import pygame; pygame.init(); print('OK')"
```

For detailed troubleshooting, see **`DEPLOYMENT.md`**.

---

## 📊 Monitoring

### Remote Validation Commands

```bash
# Check container health
docker ps
docker stats checkin-system

# View real-time logs
docker logs -f checkin-system

# Access debug log
docker exec checkin-system tail -f /app/logs/debug.log

# Check attendance records
docker exec checkin-system cat /app/records/attendance.log

# List captured photos
docker exec checkin-system ls -la /app/photos/
```

### Logs Location

- **Docker setup log**: `/var/log/checkin_setup.log` (on Pi host)
- **Application debug**: `/app/logs/debug.log` (in container)
- **Attendance records**: `/app/records/attendance.log` (in container)
- **Docker container logs**: Accessible via `docker logs checkin-system`

---

## 🔄 Update & Redeploy

If you make changes to `app.py` or dependencies:

```bash
# Push changes to Pi
scp ./app/app.py pi@raspberrypi.local:/home/pi/checkin-system/

# SSH into Pi
ssh pi@raspberrypi.local
cd /home/pi/checkin-system

# Rebuild and restart
docker compose up -d --build
```

---

## 📝 Key Features

✅ **Snoop-proof**: Identical behavior on any Linux + Docker system  
✅ **Hands-off**: Single `docker compose up` command  
✅ **Logged**: All events captured to `/app/logs/debug.log`  
✅ **Remote-friendly**: Monitor via SSH without physical access  
✅ **Auto-restart**: Survives power failures via `restart: always`  
✅ **Portable**: ARM64 Docker image works on any Raspberry Pi  

---

## 🎯 Next Steps

1. **First deployment**: Follow **Quick Start** above
2. **Detailed guide**: See **`DEPLOYMENT.md`**
3. **Application details**: See **`app/README.md`**
4. **Troubleshooting**: Consult **`DEPLOYMENT.md`** Troubleshooting section

---

## 📜 License

Internal use only.
