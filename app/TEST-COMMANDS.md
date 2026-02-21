# Complete Windows Docker Test - Step-by-Step Commands

## Prerequisites Check

Before running the test, verify everything is in place:

```powershell
# 1. Check Docker is installed
docker --version
# Expected: Docker version 28.x.x or later

# 2. Check Docker Desktop is running (should return container list)
docker ps
# If error: "Cannot connect to Docker daemon" → Start Docker Desktop first

# 3. Navigate to project folder
cd C:\path\to\CheckInSystem-Pi5\app
# Or if already in E:\clients\CheckInSystem-Pi5
cd app

# 4. Verify test files exist
ls -Name Dockerfile.test, docker-compose.test.yml, app.test.py, requirements.txt
# Should show all 4 files
```

---

## Method 1: Docker Build + Run (Recommended for First Test)

### Step 1: Build the Test Docker Image

```powershell
# Navigate to app folder
cd E:\clients\CheckInSystem-Pi5\app

# Build test image (first time: 3-5 minutes)
docker build -f Dockerfile.test -t checkin-system-test:latest .
```

**Expected output:**
```
[+] Building 120.5s (14/14) FINISHED
=> => naming to docker.io/library/checkin-system-test:latest
Successfully built...
```

---

### Step 2: Create Output Directories

```powershell
# Create directories for logs, photos, records
mkdir -p logs, photos, records
# Or on Windows:
New-Item -ItemType Directory -Path "logs" -Force
New-Item -ItemType Directory -Path "photos" -Force
New-Item -ItemType Directory -Path "records" -Force
```

---

### Step 3: Run the Test Container

```powershell
# Run test with volume mounts (keep it simple)
docker run -it `
  --name checkin-system-test `
  -v ${PWD}/logs:/app/logs `
  -v ${PWD}/photos:/app/photos `
  -v ${PWD}/records:/app/records `
  -e TEST_MODE=1 `
  -e DISPLAY_MODE=windowed `
  checkin-system-test:latest
```

**What you'll see:**
```
================================
Attendance System - TEST MODE
================================
2026-02-20 15:30:45

Environment:
  TEST_MODE=1
  DISPLAY_MODE=windowed

Starting test application...
[Pygame window opens with "System Ready" screen]

2026-02-20 15:30:50 [INFO] Showing ready screen...
2026-02-20 15:30:52 [INFO] ✓ Card read (simulated): A1B2C3D4E5F6
2026-02-20 15:30:54 [INFO] ✓ Frame captured (simulated): (600, 1024, 3)
2026-02-20 15:30:59 [INFO] ✓ Photo saved: /app/photos/attendance_A1B2C3D4E5F6_20260220_153059.jpg
2026-02-20 15:30:59 [INFO] ✓ Attendance logged: A1B2C3D4E5F6
2026-02-20 15:31:02 [INFO] Scan cycle 1 complete. Waiting...
```

---

### Step 4: Monitor Output (in Separate PowerShell Window)

**While the test is running, open a NEW PowerShell window:**

```powershell
# Navigate to the same folder
cd E:\clients\CheckInSystem-Pi5\app

# Watch debug log in real-time
Get-Content ./logs/debug.log -Wait

# OR view attendance records as they're created
Get-Content ./records/attendance.log -Wait

# OR list photos as they're generated
Watch-Command { ls ./photos | Format-Table Name, Length, LastWriteTime }
```

---

### Step 5: Stop the Test

**In the original PowerShell window (where container is running):**

```powershell
# Press Ctrl+C to stop the container
Ctrl+C

# Remove the stopped container
docker rm checkin-system-test
```

**Or do it from another PowerShell window:**

```powershell
# Stop the running container
docker stop checkin-system-test

# Remove it
docker rm checkin-system-test
```

---

## Method 2: Docker Compose (Easier Alternative)

### Step 1: Navigate to App Folder

```powershell
cd E:\clients\CheckInSystem-Pi5\app
```

---

### Step 2: Create Directories

```powershell
New-Item -ItemType Directory -Path "logs" -Force
New-Item -ItemType Directory -Path "photos" -Force
New-Item -ItemType Directory -Path "records" -Force
```

---

### Step 3: Build and Run with Compose

```powershell
# Build image and start container in one command
docker compose -f docker-compose.test.yml up --build
```

**Expected output:**
```
[+] Building 120.5s (14/14) FINISHED
[+] Running 1/1
 ✔ checkin-system-test  Created
 ✔ checkin-system-test  Started
Attaching to checkin-system-test-1
checkin-system-test-1  | ================================
checkin-system-test-1  | Attendance System - TEST MODE
checkin-system-test-1  | ================================
```

---

### Step 4: View Logs (in Separate Window)

```powershell
# View compose logs
docker compose -f docker-compose.test.yml logs -f

# OR
docker logs -f checkin-system-test-1
```

---

### Step 5: Stop and Cleanup

```powershell
# Stop and remove all compose services
docker compose -f docker-compose.test.yml down

# OR stop just the container
docker stop checkin-system-test-1
```

---

## Complete Test Workflow (Copy & Paste Ready)

### Full Script - Method 1 (Build + Run)

```powershell
# Navigate to project
cd E:\clients\CheckInSystem-Pi5\app

# Create directories
New-Item -ItemType Directory -Path "logs" -Force
New-Item -ItemType Directory -Path "photos" -Force
New-Item -ItemType Directory -Path "records" -Force

# Build Docker image
Write-Host "Building Docker image..." -ForegroundColor Green
docker build -f Dockerfile.test -t checkin-system-test:latest .

# Run container
Write-Host "Starting test container..." -ForegroundColor Green
docker run -it `
  --name checkin-system-test `
  -v ${PWD}/logs:/app/logs `
  -v ${PWD}/photos:/app/photos `
  -v ${PWD}/records:/app/records `
  -e TEST_MODE=1 `
  -e DISPLAY_MODE=windowed `
  checkin-system-test:latest

# Cleanup (run after stopping container)
Write-Host "Cleaning up..." -ForegroundColor Yellow
docker rm checkin-system-test
```

---

### Full Script - Method 2 (Docker Compose)

```powershell
# Navigate to project
cd E:\clients\CheckInSystem-Pi5\app

# Create directories
New-Item -ItemType Directory -Path "logs" -Force
New-Item -ItemType Directory -Path "photos" -Force
New-Item -ItemType Directory -Path "records" -Force

# Build and run with compose
Write-Host "Building and starting with Docker Compose..." -ForegroundColor Green
docker compose -f docker-compose.test.yml up --build

# Cleanup (run after stopping with Ctrl+C)
Write-Host "Cleaning up..." -ForegroundColor Yellow
docker compose -f docker-compose.test.yml down
```

---

## Verify Test Results

### After Test Completes (Stop Container First)

```powershell
cd E:\clients\CheckInSystem-Pi5\app

# 1. Check logs
Write-Host "=== DEBUG LOG ===" -ForegroundColor Cyan
Get-Content ./logs/debug.log -Tail 50

# 2. Check attendance records
Write-Host "`n=== ATTENDANCE RECORDS ===" -ForegroundColor Cyan
Get-Content ./records/attendance.log

# 3. Check photos generated
Write-Host "`n=== PHOTOS GENERATED ===" -ForegroundColor Cyan
ls ./photos | Format-Table Name, Length, LastWriteTime

# 4. Summary
Write-Host "`n=== TEST SUMMARY ===" -ForegroundColor Green
$photoCount = (ls ./photos | Measure-Object).Count
$recordCount = (Get-Content ./records/attendance.log | Measure-Object -Line).Lines
Write-Host "Photos captured: $photoCount"
Write-Host "Attendance records: $recordCount"
```

---

## Troubleshooting Commands

### If Docker Daemon Won't Start

```powershell
# Check Docker service status
Get-Service Docker

# Start Docker service (if using Docker on Windows 10/11 Pro)
Start-Service Docker

# Or start Docker Desktop GUI
Start-Process "C:\Program Files\Docker\Docker\Docker Desktop.exe"

# Wait for it to be ready
Start-Sleep -Seconds 15
docker ps
```

---

### If Build Fails

```powershell
# Clean rebuild (remove old image first)
docker rmi checkin-system-test:latest -f
docker build -f Dockerfile.test -t checkin-system-test:latest --no-cache .
```

---

### If Container Won't Start

```powershell
# Check image exists
docker images | grep checkin-system-test

# Try running with simpler command (no volumes)
docker run -it checkin-system-test:latest

# If that works, then add volumes one by one
docker run -it -v ${PWD}/logs:/app/logs checkin-system-test:latest
```

---

### View Active Containers

```powershell
# List running containers
docker ps

# List all containers (running + stopped)
docker ps -a

# View container logs
docker logs checkin-system-test

# View logs with last 100 lines
docker logs --tail 100 checkin-system-test

# Follow logs in real-time
docker logs -f checkin-system-test
```

---

### Clean Up Everything

```powershell
# Remove stopped container
docker rm checkin-system-test

# Remove image
docker rmi checkin-system-test:latest

# Remove all test directories
Remove-Item -Recurse -Force logs, photos, records

# Remove all unused Docker resources (be careful!)
docker system prune -a
```

---

## Expected Timeline

| Step | Time | What's Happening |
|------|------|-----------------|
| Build image | 3-5 min | Installing Python, pygame, opencv, dependencies |
| Start container | 5-10 sec | Container initializes, Python starts |
| First scan cycle | 5 sec | Card scan → photo capture → display → log |
| Subsequent cycles | 5 sec each | Repeats automatically every few cycles |

---

## Success Criteria

✅ **Test Passed If:**
- Container runs without errors
- Pygame window appears (even if just showing colored rectangles)
- New files appear in `./logs/`, `./photos/`, `./records/`
- `./records/attendance.log` shows entries with card UIDs and photo paths
- `./logs/debug.log` shows hardware detection messages

❌ **If Anything Fails:**
1. Check the debug log: `Get-Content ./logs/debug.log`
2. Check container logs: `docker logs checkin-system-test`
3. Ensure Docker Desktop is running: `docker ps`
4. Try rebuilding with `--no-cache`: `docker build --no-cache -f Dockerfile.test ...`

---

## Next Steps After Successful Test

1. ✅ Verify all files are generated
2. ✅ Review logs for any warnings or errors
3. ✅ If everything works, move to Raspberry Pi deployment
4. ✅ Use original `Dockerfile` + `docker-compose.yml` on Pi
5. ✅ Real hardware will auto-detect and replace simulated hardware

See **`DEPLOYMENT.md`** for Raspberry Pi setup.
