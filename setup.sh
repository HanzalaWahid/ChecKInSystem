#!/usr/bin/env bash
set -euo pipefail

LOG="/var/log/checkin_setup.log"
# Friendly wrapper logging
log() {
  echo "$(date --rfc-3339=seconds) $*" | tee -a "$LOG"
}

if [[ "$EUID" -ne 0 ]]; then
  echo "This script must be run with sudo or as root. Example: sudo ./setup.sh"
  exit 2
fi

log "=== Checkin System Docker setup started ==="

ARCH=$(dpkg --print-architecture || uname -m)
log "Detected architecture: $ARCH"

# Only warn if not arm64 (Raspberry Pi 5 expected arch is arm64)
if [[ "$ARCH" != "arm64" && "$ARCH" != "armhf" && "$ARCH" != "aarch64" ]]; then
  log "WARNING: Detected architecture ($ARCH) is not typical Raspberry Pi arm64. Proceeding, but verify compatibility."
fi

# Detect non-interactive apt
export DEBIAN_FRONTEND=noninteractive

log "Updating apt and installing prerequisites..."
apt-get update -y >>"$LOG" 2>&1 || { log "apt-get update failed"; exit 3; }
apt-get install -y ca-certificates curl gnupg lsb-release >>"$LOG" 2>&1

log "Adding Docker GPG key and repository..."
mkdir -p /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/debian/gpg | gpg --dearmor -o /etc/apt/keyrings/docker.gpg >>"$LOG" 2>&1
chmod a+r /etc/apt/keyrings/docker.gpg

# Use lsb_release to identify suite (buster/bookworm/etc). Fall back to "bookworm" if unknown.
DISTRO_CODENAME=$(lsb_release -cs 2>/dev/null || echo "bookworm")
log "Using distro codename: $DISTRO_CODENAME"

cat > /etc/apt/sources.list.d/docker.list <<EOF
deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] https://download.docker.com/linux/debian $DISTRO_CODENAME stable
EOF

log "Updating apt cache after adding Docker repo..."
apt-get update -y >>"$LOG" 2>&1

log "Installing Docker Engine, CLI, containerd, and docker compose plugin..."
apt-get install -y docker-ce docker-ce-cli containerd.io docker-compose-plugin >>"$LOG" 2>&1 || {
  log "apt install of docker packages failed. As fallback, trying the convenience install script..."
  # fallback to official convenience script (less preferred but effective)
  curl -fsSL https://get.docker.com -o /tmp/get-docker.sh
  sh /tmp/get-docker.sh >>"$LOG" 2>&1 || { log "Fallback Docker install failed"; exit 4; }
}

log "Enabling and starting docker service..."
systemctl enable --now docker >>"$LOG" 2>&1 || { log "Failed to enable/start docker"; exit 5; }

# Add the primary non-root user to docker group so docker can be used without sudo
TARGET_USER="${SUDO_USER:-pi}"
if id -u "$TARGET_USER" >/dev/null 2>&1; then
  log "Adding user '$TARGET_USER' to docker group..."
  usermod -aG docker "$TARGET_USER" >>"$LOG" 2>&1 || log "usermod returned non-zero (may be fine)"
else
  log "User '$TARGET_USER' not found on system; skipping usermod step"
fi

# Optional: enable ssh if not enabled (useful for remote access)
if systemctl is-enabled ssh >/dev/null 2>&1; then
  log "SSH already enabled"
else
  if systemctl list-unit-files | grep -q '^ssh.service'; then
    log "Enabling and starting ssh service..."
    systemctl enable --now ssh >>"$LOG" 2>&1 || log "Failed to enable/start ssh service"
  else
    log "SSH service not found; skipping enabling SSH"
  fi
fi

log "Verifying docker is operational (docker --version & docker info)..."
docker --version >>"$LOG" 2>&1 || { log "docker --version failed"; }
# docker info may fail if run with restricted permissions; run as sudo
docker info >>"$LOG" 2>&1 || log "docker info returned non-zero (may be normal in some environments)"

log "Creating helper system directory for device access hints..."
mkdir -p /opt/checkin-system >>"$LOG" 2>&1 || true
chown root:root /opt/checkin-system || true

cat > /opt/checkin-system/README <<EOF
This directory stores helper files for the Checkin System.
When you deploy your repository's docker-compose stack, ensure the compose file maps:
  - /dev/video0 (camera) into the container
  - /dev/bus/usb (NFC reader) into the container
And ensure the compose service uses: restart: always
EOF

log "Setup complete. Docker is installed and enabled."

cat <<EOF
=== Setup complete ===
Logs: $LOG
Next steps (example):
1) Upload your repo or copy docker-compose.yml and the project to the Pi (e.g., via scp or git clone).
2) From the project directory run (as the same user you added to docker group or via sudo):
   sudo docker compose up -d --build
   # OR if using the legacy docker-compose binary: sudo docker-compose up -d --build
3) If you added the non-root user to the docker group, log out and log back in (or run: newgrp docker) so the group change takes effect.

Note: This script is idempotent and safe to re-run. Check $LOG for troubleshooting details.
EOF

log "=== Checkin System Docker setup finished ==="
exit 0
