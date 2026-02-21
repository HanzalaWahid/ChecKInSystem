# Checkin System - Remote Deployment Guide

## Overview

This guide covers how to transfer and run the Docker setup on a Raspberry Pi 5 over SSH. The `setup.sh` script installs Docker Engine and Docker Compose plugin, then you can deploy the containerized attendance system.

---

## Prerequisites

- **Raspberry Pi 5** running Raspberry Pi OS (Debian-based)
- **SSH enabled** on the Pi (default in most recent images)
- **Network connectivity** (Ethernet or WiFi) and known Pi hostname/IP
- **Your development machine** with the project files

---

## Quick Start (Copy & Paste)

### Step 1: Transfer the setup script to the Pi

From your development machine (PowerShell on Windows):

```powershell
# Replace "pi@raspberrypi.local" with your Pi's user@hostname
scp .\setup.sh pi@raspberrypi.local:/home/pi/
```

**Or on macOS/Linux:**

```bash
scp ./setup.sh pi@raspberrypi.local:/home/pi/
```

### Step 2: SSH into the Pi and run the setup script

```bash
ssh pi@raspberrypi.local
sudo chmod +x ~/setup.sh
sudo ~/setup.sh
```

The script will:
- Install Docker Engine and Docker Compose plugin
- Enable and start the Docker service
- Add the `pi` user to the docker group
- Enable SSH for remote access
- Log all actions to `/var/log/checkin_setup.log`

**Output:** You'll see a summary with next steps. **The script is idempotent**—safe to re-run if needed.

### Step 3: After setup completes, refresh your group membership

```bash
newgrp docker
# OR log out and back in for the change to take effect
```

### Step 4: Transfer the project repository to the Pi

From your development machine:

```powershell
# Option A: Clone from Git (if using a Git repository)
ssh pi@raspberrypi.local "cd /home/pi && git clone <your-repo-url> checkin-system"

# Option B: Transfer your local project folder
scp -r .\CheckInSystem-Pi5 pi@raspberrypi.local:/home/pi/checkin-system
```

### Step 5: Deploy the container

```bash
ssh pi@raspberrypi.local
cd /home/pi/checkin-system
sudo docker compose up -d --build
```

The container will:
- Build the Docker image (first run takes ~2–5 minutes)
- Start in detached mode (`-d`)
- Auto-restart if the Pi reboots (`restart: always`)
- Mount `/dev/video0` (camera) and `/dev/bus/usb` (NFC reader)

---

## Validation & Troubleshooting

### Check if the container is running

```bash
ssh pi@raspberrypi.local
docker ps
# Look for the checkin-system container with status "Up"
```

### View container logs

```bash
docker logs -f checkin-system
# Press Ctrl+C to exit
```

### Check hardware detection logs

```bash
# The application logs to debug.log inside the container
docker exec checkin-system tail -f /app/debug.log
```

### Common Issues

#### 1. **Permission denied: docker command**
- The `pi` user may not be in the docker group yet
- Solution: Run with `sudo` or log out/back in after setup

```bash
sudo docker ps
# OR
newgrp docker && docker ps
```

#### 2. **Cannot connect to Pi (SSH timeout)**
- Verify the Pi is on the network: `ping raspberrypi.local`
- Check the Pi's IP address on your router
- Use IP directly if hostname doesn't resolve: `ssh pi@192.168.x.x`

#### 3. **Docker or docker compose not found**
- Re-run the setup script: `sudo ~/setup.sh`
- Check the log: `sudo cat /var/log/checkin_setup.log`

#### 4. **Cannot access camera or NFC reader inside container**
- Verify the devices exist: `ls -la /dev/video0 /dev/bus/usb`
- Check docker-compose.yml has the correct device mappings
- Ensure the container runs with `--privileged` or proper `devices:` entries

#### 5. **Container exits immediately after starting**
- Check logs: `docker logs checkin-system`
- Look for missing dependencies or runtime errors in `debug.log`

---

## Remote Monitoring

Since the hardware is remote, here are key commands for validation:

```bash
# Check if camera device is accessible
docker exec checkin-system ls -la /dev/video0

# Check if NFC device is accessible
docker exec checkin-system ls -la /dev/bus/usb

# View application debug log (real-time)
docker exec checkin-system tail -f /app/debug.log

# Check container resource usage
docker stats checkin-system

# Restart the container if needed
docker restart checkin-system

# Stop the container
docker stop checkin-system

# Start the container
docker start checkin-system
```

---

## Idempotent Re-runs

If you need to re-run `setup.sh` (e.g., after a Pi reboot or to upgrade Docker):

```bash
sudo ~/setup.sh
```

The script is safe to re-run—it will:
- Skip already-installed packages
- Refresh repository keys
- Ensure Docker is enabled and running
- Update the log file

---

## Additional Notes

- **Network access:** Once deployed, SSH into the Pi to monitor or debug
- **Log location on Pi:** `/var/log/checkin_setup.log` (Docker setup logs)
- **Application logs inside container:** Typically in `/app/debug.log` (as per PRD requirements)
- **Auto-restart:** The Docker Compose service has `restart: always` set, so it will recover from power failures

---

## Support

If issues persist:
1. Check `/var/log/checkin_setup.log` on the Pi for setup errors
2. Run `docker logs checkin-system` for container runtime errors
3. Verify hardware connections (camera, NFC reader, screen) are properly seated
4. Confirm network connectivity with `ping` and `ssh` before troubleshooting further
