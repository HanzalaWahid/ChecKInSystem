#!/usr/bin/env python3
"""
Attendance System MVP - Containerized for Raspberry Pi 5
Cross-platform GUI (Linux / Windows)
Features:
  - NFC card reading (ACS ACR1252U)
  - Camera capture (Logitech C500)
  - Fullscreen Pygame UI (1024x600 on Pi, windowed on Windows)
  - Photo display & verification
  - Comprehensive debug logging
"""

import os
import sys
import logging
import time
from datetime import datetime
from pathlib import Path
from typing import Optional
import platform

import pygame
import cv2
import nfc
from PIL import Image
import random

# ========================================================================
# LOGGING SETUP
# ========================================================================

LOG_DIR = Path("/app/logs")
LOG_DIR.mkdir(parents=True, exist_ok=True)
DEBUG_LOG = LOG_DIR / "debug.log"

logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[
        logging.FileHandler(DEBUG_LOG),
        logging.StreamHandler(sys.stdout),
    ],
)
logger = logging.getLogger(__name__)

logger.info("=" * 80)
logger.info("ATTENDANCE SYSTEM STARTED")
logger.info("=" * 80)

# ========================================================================
# HARDWARE DETECTION
# ========================================================================

def detect_hardware():
    logger.info("Detecting hardware...")

    # Camera check
    camera_found = False
    try:
        cap = cv2.VideoCapture(0)
        if cap.isOpened():
            camera_found = True
            ret, frame = cap.read()
            if ret:
                logger.info(f"[OK] Camera detected: {frame.shape}")
            else:
                logger.warning("[WARN] Camera present but cannot read frame")
            cap.release()
        else:
            logger.warning("[WARN] Camera not found")
    except Exception as e:
        logger.error(f"[ERROR] Camera error: {e}")

    # NFC check
    nfc_found = False
    try:
        readers = nfc.ContactlessFrontend()
        if readers:
            logger.info(f"[OK] NFC reader detected: {readers}")
            nfc_found = True
    except Exception as e:
        logger.warning(f"[WARN] NFC reader check: {e}")
        logger.info("NFC will be attempted at runtime")

    logger.info(f"[INFO] Hardware Status - Camera: {camera_found}, NFC: {nfc_found}")
    return camera_found, nfc_found

# ========================================================================
# PYGAME UI
# ========================================================================

class AttendanceUI:
    SCREEN_WIDTH = 1024
    SCREEN_HEIGHT = 600

    COLOR_BG = (30, 30, 30)
    COLOR_TEXT = (255, 255, 255)
    COLOR_ACCENT = (0, 150, 255)
    COLOR_SUCCESS = (0, 200, 100)
    COLOR_ERROR = (255, 50, 50)

    def __init__(self):
        # Cross-platform SDL setup
        if platform.system() == "Linux":
            os.environ['SDL_VIDEODRIVER'] = 'fbcon'
            os.environ['SDL_FBDEV'] = '/dev/fb0'
            os.environ['SDL_MOUSEDRV'] = 'tslib'
            os.environ['SDL_MOUSEDEV'] = '/dev/input/touchscreen'
            fullscreen_flag = pygame.FULLSCREEN
        else:
            # Windows / macOS
            fullscreen_flag = 0  # windowed
            self.SCREEN_WIDTH = 960
            self.SCREEN_HEIGHT = 540

        pygame.init()
        self.screen = pygame.display.set_mode((self.SCREEN_WIDTH, self.SCREEN_HEIGHT), fullscreen_flag)
        pygame.display.set_caption("Attendance System")
        self.clock = pygame.time.Clock()
        self.font_large = pygame.font.Font(None, 64)
        self.font_medium = pygame.font.Font(None, 48)
        self.font_small = pygame.font.Font(None, 32)
        logger.info(f"[OK] Pygame UI initialized: {self.SCREEN_WIDTH}x{self.SCREEN_HEIGHT}")

    def draw_ready_screen(self):
        self.screen.fill(self.COLOR_BG)
        title_text = self.font_large.render("System Ready", True, self.COLOR_ACCENT)
        self.screen.blit(title_text, title_text.get_rect(center=(self.SCREEN_WIDTH//2, 100)))
        instruction_text = self.font_medium.render("Scan NFC Card", True, self.COLOR_TEXT)
        self.screen.blit(instruction_text, instruction_text.get_rect(center=(self.SCREEN_WIDTH//2, 300)))
        indicator_color = self.COLOR_SUCCESS if int(time.time() * 2) % 2 else self.COLOR_ACCENT
        pygame.draw.circle(self.screen, indicator_color, (self.SCREEN_WIDTH//2, 450), 15)
        pygame.display.flip()

    def draw_processing_screen(self, card_uid: str):
        self.screen.fill(self.COLOR_BG)
        title_text = self.font_large.render("Processing...", True, self.COLOR_ACCENT)
        self.screen.blit(title_text, title_text.get_rect(center=(self.SCREEN_WIDTH//2, 150)))
        uid_text = self.font_small.render(f"Card: {card_uid}", True, self.COLOR_TEXT)
        self.screen.blit(uid_text, uid_text.get_rect(center=(self.SCREEN_WIDTH//2, 300)))
        pygame.draw.circle(self.screen, self.COLOR_ACCENT, (self.SCREEN_WIDTH//2, 450), 30, 5)
        pygame.display.flip()

    def draw_live_preview(self, camera, duration: float = 4.5):
        start_time = time.time()
        final_frame = None
        while time.time() - start_time < duration:
            frame_bgr = camera.capture_frame(silent=True)
            if frame_bgr is None:
                return None
            final_frame = frame_bgr
            
            try:
                frame_rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
                frame_pil = Image.fromarray(frame_rgb).resize((self.SCREEN_WIDTH, self.SCREEN_HEIGHT))
                frame_surf = pygame.image.fromstring(frame_pil.tobytes(), frame_pil.size, frame_pil.mode)

                self.screen.blit(frame_surf, (0, 0))
                remaining = int(duration - (time.time() - start_time)) + 1
                
                # Draw countdown overlay
                countdown_text = self.font_large.render(f"Get ready... {remaining}", True, self.COLOR_TEXT)
                text_rect = countdown_text.get_rect(center=(self.SCREEN_WIDTH//2, self.SCREEN_HEIGHT - 60))
                
                # Dark background for text visibility
                padding = 20
                bg_rect = pygame.Rect(text_rect.left - padding, text_rect.top - padding, 
                                      text_rect.width + padding*2, text_rect.height + padding*2)
                overlay = pygame.Surface((bg_rect.width, bg_rect.height))
                overlay.set_alpha(150)
                overlay.fill((0, 0, 0))
                self.screen.blit(overlay, bg_rect.topleft)
                
                self.screen.blit(countdown_text, text_rect)

                pygame.display.flip()
                pygame.event.pump()
                self.clock.tick(30)
            except Exception as e:
                logger.error(f"[ERROR] Error displaying live preview: {e}")
                return None
        
        logger.info("[OK] Live preview completed")
        return final_frame

    def draw_photo_screen(self, frame_bgr, duration: float = 2.0):
        try:
            frame_rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
            frame_pil = Image.fromarray(frame_rgb).resize((self.SCREEN_WIDTH, self.SCREEN_HEIGHT))
            frame_surf = pygame.image.fromstring(frame_pil.tobytes(), frame_pil.size, frame_pil.mode)
            
            # Shutter flash effect
            self.screen.fill((255, 255, 255))
            pygame.display.flip()
            time.sleep(0.1)

            start_time = time.time()
            while time.time() - start_time < duration:
                self.screen.blit(frame_surf, (0, 0))
                
                # Success indicator
                success_text = self.font_large.render("Photo Captured", True, self.COLOR_SUCCESS)
                self.screen.blit(success_text, success_text.get_rect(center=(self.SCREEN_WIDTH//2, 50)))
                
                remaining = int(duration - (time.time() - start_time))
                countdown_text = self.font_small.render(f"Returning in {remaining}s", True, self.COLOR_ACCENT)
                self.screen.blit(countdown_text, countdown_text.get_rect(bottomright=(self.SCREEN_WIDTH-20, self.SCREEN_HEIGHT-20)))
                pygame.display.flip()
                pygame.event.pump()
                self.clock.tick(10)

            logger.info("[OK] Photo display completed")
            return True
        except Exception as e:
            logger.error(f"[ERROR] Error displaying photo: {e}")
            return False

    def draw_error_screen(self, message: str, duration: int = 3):
        start_time = time.time()
        while time.time() - start_time < duration:
            self.screen.fill(self.COLOR_BG)
            error_text = self.font_medium.render("ERROR", True, self.COLOR_ERROR)
            self.screen.blit(error_text, error_text.get_rect(center=(self.SCREEN_WIDTH//2, 200)))
            msg_text = self.font_small.render(message, True, self.COLOR_TEXT)
            self.screen.blit(msg_text, msg_text.get_rect(center=(self.SCREEN_WIDTH//2, 350)))
            pygame.display.flip()
            pygame.event.pump()
            self.clock.tick(10)

    def quit(self):
        pygame.quit()
        logger.info("Pygame quit")

# ========================================================================
# NFC READER
# ========================================================================

class NFCReader:
    def __init__(self):
        self.reader = None
        self._initialize()

    def _initialize(self):
        try:
            import usb
            self.reader = nfc.ContactlessFrontend()
            logger.info(f"[OK] NFC reader initialized: {self.reader}")
        except Exception as e:
            logger.warning(f"[WARN] NFC not ready: {e}")
            self.reader = None

    def read_card(self, timeout: float = 30) -> Optional[str]:
        if not self.reader:
            logger.info("[SIM] Simulating NFC card read")
            return self._simulate_card_read()
        try:
            tag = self.reader.connect(rdwr={'on-connect': lambda tag: False}, timeout=timeout)
            if tag:
                uid = tag.nfcid.hex().upper()
                logger.info(f"[OK] Card read: {uid}")
                return uid
        except Exception as e:
            logger.error(f"[ERROR] NFC read error: {e}")
        return None

    def _simulate_card_read(self) -> str:
        uid = ''.join(f'{random.randint(0,255):02X}' for _ in range(7))
        logger.info(f"[SIM] Card: {uid}")
        return uid

# ========================================================================
# CAMERA MANAGER
# ========================================================================

class CameraManager:
    def __init__(self, device: int = 0):
        self.device = device
        self.cap = None
        self._initialize()

    def _initialize(self):
        try:
            self.cap = cv2.VideoCapture(self.device)
            if self.cap.isOpened():
                self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1024)
                self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 600)
                for _ in range(5):
                    self.cap.read()
                logger.info("[OK] Camera initialized")
            else:
                logger.error(f"[ERROR] Camera {self.device} not found")
                self.cap = None
        except Exception as e:
            logger.error(f"[ERROR] Camera init error: {e}")
            self.cap = None

    def capture_frame(self, silent=True):
        if not self.cap:
            if not silent:
                logger.warning("[SIM] Camera not available, generating placeholder frame")
            return self._generate_placeholder_frame()
        ret, frame = self.cap.read()
        if ret:
            if not silent:
                logger.info(f"[OK] Frame captured: {frame.shape}")
            return frame
        if not silent:
            logger.error("[ERROR] Failed to capture frame")
        return None

    def _generate_placeholder_frame(self):
        frame = cv2.imread("/app/assets/placeholder.png") if Path("/app/assets/placeholder.png").exists() else None
        if frame is None:
            frame = 255 * np.ones((self.SCREEN_HEIGHT, self.SCREEN_WIDTH, 3), dtype='uint8')
        return frame

    def save_photo(self, frame, uid: str) -> Optional[str]:
        photo_dir = Path("/app/photos")
        photo_dir.mkdir(parents=True, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filepath = photo_dir / f"attendance_{uid}_{timestamp}.jpg"
        cv2.imwrite(str(filepath), frame)
        logger.info(f"[OK] Photo saved: {filepath}")
        return str(filepath)

    def release(self):
        if self.cap:
            self.cap.release()
            logger.info("Camera released")

# ========================================================================
# MAIN ATTENDANCE SYSTEM
# ========================================================================

class AttendanceSystem:
    def __init__(self):
        logger.info("[INFO] Initializing Attendance System...")
        self.ui = AttendanceUI()
        self.nfc = NFCReader()
        self.camera = CameraManager()
        self.attendance_records = Path("/app/records/attendance.log")
        self.attendance_records.parent.mkdir(parents=True, exist_ok=True)
        logger.info("[OK] System initialized")

    def log_attendance(self, card_uid: str, photo_path: Optional[str] = None):
        with open(self.attendance_records, "a") as f:
            timestamp = datetime.now().isoformat()
            f.write(f"{timestamp} | Card: {card_uid} | Photo: {photo_path or 'N/A'}\n")
        logger.info(f"[OK] Attendance logged: {card_uid}")

    def process_card_scan(self):
        self.ui.draw_ready_screen()
        card_uid = self.nfc.read_card(timeout=30)
        if not card_uid:
            self.ui.draw_error_screen("No Card Detected")
            return
            
        self.ui.draw_processing_screen(card_uid)
        time.sleep(0.5) # Brief pause to acknowledge card scan
        
        # Display 4.5 seconds live video preview before final capture
        frame = self.ui.draw_live_preview(self.camera, duration=4.5)
        
        if frame is None:
            self.ui.draw_error_screen("Camera Error")
            self.log_attendance(card_uid)
            return
            
        self.ui.draw_photo_screen(frame, duration=2.0)
        photo_path = self.camera.save_photo(frame, card_uid)
        self.log_attendance(card_uid, photo_path)

    def run(self):
        try:
            while True:
                self.process_card_scan()
                time.sleep(1)
        except KeyboardInterrupt:
            logger.info("[INFO] Shutdown signal received")
        finally:
            self.shutdown()

    def shutdown(self):
        logger.info("[INFO] Shutting down...")
        self.camera.release()
        self.ui.quit()
        logger.info("="*80)
        logger.info("ATTENDANCE SYSTEM STOPPED")
        logger.info("="*80)

# ========================================================================
# ENTRY POINT
# ========================================================================

if __name__ == "__main__":
    try:
        detect_hardware()
        system = AttendanceSystem()
        system.run()
    except Exception as e:
        logger.critical(f"[CRITICAL] Uncaught exception: {e}", exc_info=True)
        sys.exit(1)