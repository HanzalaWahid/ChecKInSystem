#!/usr/bin/env python3
"""
Attendance System MVP - TEST/WINDOWS COMPATIBLE VERSION
Features:
  - Simulated NFC card reading
  - Simulated camera (generates test frames)
  - Pygame UI (windowed or fullscreen)
  - Full debug logging
  - Works on Windows Docker without physical hardware
"""

import os
import sys
import logging
import time
import threading
import random
from datetime import datetime
from pathlib import Path
from typing import Optional, Tuple

import pygame
import cv2
from PIL import Image

# ============================================================================
# CONFIGURATION
# ============================================================================

TEST_MODE = os.getenv('TEST_MODE', '1').lower() in ('1', 'true', 'yes')
DISPLAY_MODE = os.getenv('DISPLAY_MODE', 'windowed')  # 'windowed' or 'fullscreen'

# ============================================================================
# LOGGING SETUP
# ============================================================================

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
logger.info("ATTENDANCE SYSTEM STARTED (TEST MODE)")
logger.info("=" * 80)
logger.info(f"TEST_MODE: {TEST_MODE}")
logger.info(f"DISPLAY_MODE: {DISPLAY_MODE}")

# ============================================================================
# HARDWARE DETECTION (Simulated)
# ============================================================================

def detect_hardware():
    """Log and verify hardware availability (simulated for testing)."""
    logger.info("Detecting hardware (SIMULATED)...")
    
    # Simulate camera detection
    logger.info("✓ Camera detected (SIMULATED): 1024x600 @ 30fps")
    
    # Simulate NFC reader detection
    logger.info("✓ NFC reader detected (SIMULATED): ACS ACR1252U")
    
    logger.info("Hardware Status - Camera: ✓ (sim), NFC: ✓ (sim)")
    return True, True

# ============================================================================
# PYGAME UI MANAGER
# ============================================================================

class AttendanceUI:
    """Pygame UI for the attendance system (Windows-compatible)."""
    
    SCREEN_WIDTH = 1024
    SCREEN_HEIGHT = 600
    
    # Colors
    COLOR_BG = (30, 30, 30)
    COLOR_TEXT = (255, 255, 255)
    COLOR_ACCENT = (0, 150, 255)
    COLOR_SUCCESS = (0, 200, 100)
    COLOR_ERROR = (255, 50, 50)
    COLOR_INFO = (100, 200, 255)
    
    def __init__(self):
        """Initialize Pygame and create display."""
        # Use windowed mode for development/testing
        pygame.init()
        
        if DISPLAY_MODE == 'fullscreen':
            self.screen = pygame.display.set_mode(
                (self.SCREEN_WIDTH, self.SCREEN_HEIGHT),
                pygame.FULLSCREEN
            )
            logger.info("Pygame fullscreen mode enabled")
        else:
            self.screen = pygame.display.set_mode(
                (self.SCREEN_WIDTH, self.SCREEN_HEIGHT)
            )
            logger.info(f"Pygame windowed mode: {self.SCREEN_WIDTH}x{self.SCREEN_HEIGHT}")
        
        pygame.display.set_caption("Attendance System - TEST MODE")
        self.clock = pygame.time.Clock()
        self.font_large = pygame.font.Font(None, 64)
        self.font_medium = pygame.font.Font(None, 48)
        self.font_small = pygame.font.Font(None, 32)
        
        logger.info(f"✓ Pygame UI initialized")
    
    def draw_ready_screen(self):
        """Draw "System Ready / Scan Card" screen."""
        self.screen.fill(self.COLOR_BG)
        
        # Title
        title_text = self.font_large.render("System Ready", True, self.COLOR_ACCENT)
        title_rect = title_text.get_rect(center=(self.SCREEN_WIDTH // 2, 100))
        self.screen.blit(title_text, title_rect)
        
        # Instruction
        instruction_text = self.font_medium.render("Scan NFC Card", True, self.COLOR_TEXT)
        instruction_rect = instruction_text.get_rect(center=(self.SCREEN_WIDTH // 2, 250))
        self.screen.blit(instruction_text, instruction_rect)
        
        # Status indicator (blinking)
        indicator_color = self.COLOR_SUCCESS if int(time.time() * 2) % 2 else self.COLOR_ACCENT
        pygame.draw.circle(self.screen, indicator_color, (self.SCREEN_WIDTH // 2, 400), 15)
        
        # Test mode indicator
        test_text = self.font_small.render("[TEST MODE] Press SPACE to simulate card scan", True, self.COLOR_INFO)
        test_rect = test_text.get_rect(midbottom=(self.SCREEN_WIDTH // 2, self.SCREEN_HEIGHT - 20))
        self.screen.blit(test_text, test_rect)
        
        pygame.display.flip()
    
    def draw_processing_screen(self, card_uid: str):
        """Draw "Processing..." animation screen."""
        self.screen.fill(self.COLOR_BG)
        
        # Title
        title_text = self.font_large.render("Processing...", True, self.COLOR_ACCENT)
        title_rect = title_text.get_rect(center=(self.SCREEN_WIDTH // 2, 100))
        self.screen.blit(title_text, title_rect)
        
        # Card UID
        uid_text = self.font_small.render(f"Card UID: {card_uid}", True, self.COLOR_TEXT)
        uid_rect = uid_text.get_rect(center=(self.SCREEN_WIDTH // 2, 250))
        self.screen.blit(uid_text, uid_rect)
        
        # Status
        status_text = self.font_small.render("Capturing photo...", True, self.COLOR_SUCCESS)
        status_rect = status_text.get_rect(center=(self.SCREEN_WIDTH // 2, 350))
        self.screen.blit(status_text, status_rect)
        
        # Loading animation (spinner)
        spinner_angle = (time.time() * 360) % 360
        spinner_pos = (self.SCREEN_WIDTH // 2, 450)
        pygame.draw.circle(self.screen, self.COLOR_ACCENT, spinner_pos, 30, 5)
        
        pygame.display.flip()
    
    def draw_photo_screen(self, frame_bgr) -> bool:
        """
        Display captured photo for 5 seconds.
        Returns True if display completed successfully.
        """
        try:
            # Convert OpenCV BGR to RGB
            frame_rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
            frame_pil = Image.fromarray(frame_rgb)
            
            # Scale to screen size
            frame_pil = frame_pil.resize((self.SCREEN_WIDTH, self.SCREEN_HEIGHT))
            
            # Convert to Pygame surface
            frame_surf = pygame.image.fromstring(
                frame_pil.tobytes(),
                frame_pil.size,
                frame_pil.mode
            )
            
            # Display for 5 seconds
            start_time = time.time()
            while time.time() - start_time < 5:
                self.screen.blit(frame_surf, (0, 0))
                
                # Show countdown
                remaining = int(5 - (time.time() - start_time))
                countdown_text = self.font_small.render(
                    f"Returning in {remaining}s", True, self.COLOR_ACCENT
                )
                countdown_rect = countdown_text.get_rect(
                    bottomright=(self.SCREEN_WIDTH - 20, self.SCREEN_HEIGHT - 20)
                )
                self.screen.blit(countdown_text, countdown_rect)
                
                pygame.display.flip()
                self._handle_events()
                self.clock.tick(10)
            
            logger.info("✓ Photo display completed")
            return True
        except Exception as e:
            logger.error(f"✗ Error displaying photo: {e}")
            return False
    
    def draw_error_screen(self, message: str, duration: int = 3):
        """Display error message for specified duration."""
        start_time = time.time()
        while time.time() - start_time < duration:
            self.screen.fill(self.COLOR_BG)
            
            error_text = self.font_medium.render("ERROR", True, self.COLOR_ERROR)
            error_rect = error_text.get_rect(center=(self.SCREEN_WIDTH // 2, 200))
            self.screen.blit(error_text, error_rect)
            
            msg_text = self.font_small.render(message, True, self.COLOR_TEXT)
            msg_rect = msg_text.get_rect(center=(self.SCREEN_WIDTH // 2, 350))
            self.screen.blit(msg_text, msg_rect)
            
            pygame.display.flip()
            self._handle_events()
            self.clock.tick(10)
    
    def _handle_events(self):
        """Handle Pygame events (for testing and quit)."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                logger.info("Quit event received")
                sys.exit(0)
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    logger.info("ESC pressed, quitting")
                    sys.exit(0)
    
    def quit(self):
        """Safely shutdown Pygame."""
        pygame.quit()
        logger.info("Pygame quit")

# ============================================================================
# SIMULATED NFC READER
# ============================================================================

class NFCReader:
    """Simulated NFC reader for testing."""
    
    def __init__(self):
        """Initialize simulated NFC reader."""
        logger.info("✓ NFC reader initialized (SIMULATED)")
    
    def read_card(self, timeout: float = 30) -> Optional[str]:
        """
        Simulated card read - generates random UID.
        In real app, this would use nfcpy.
        """
        logger.info(f"Waiting for NFC card (timeout: {timeout}s)...")
        logger.info("[TEST] Press SPACE in the Pygame window to simulate a card scan")
        
        # Simulate random delay and generate UID
        time.sleep(2)
        uid = ''.join(f'{random.randint(0, 255):02X}' for _ in range(7))
        logger.info(f"✓ Card read (simulated): {uid}")
        return uid

# ============================================================================
# SIMULATED CAMERA
# ============================================================================

class CameraManager:
    """Simulated camera for testing."""
    
    def __init__(self):
        """Initialize simulated camera."""
        logger.info("✓ Camera initialized (SIMULATED - generates test frames)")
    
    def capture_frame(self) -> Optional[object]:
        """Generate a test frame (colorful pattern with timestamp)."""
        try:
            # Create a colorful test frame
            frame = self._generate_test_frame()
            logger.info(f"✓ Frame captured (simulated): {frame.shape}")
            return frame
        except Exception as e:
            logger.error(f"✗ Capture error: {e}")
            return None
    
    def _generate_test_frame(self):
        """Generate a test frame with gradients and timestamp."""
        width, height = 1024, 600
        frame = cv2.zeros((height, width, 3), dtype='uint8')
        
        # Create colorful gradient background
        for y in range(height):
            frame[y, :, 0] = int((y / height) * 255)  # Blue gradient
            frame[y, :, 1] = int(((height - y) / height) * 255)  # Green gradient
            frame[y, :, 2] = 100  # Red constant
        
        # Add test pattern (checkerboard)
        for i in range(0, width, 50):
            for j in range(0, height, 50):
                if ((i // 50) + (j // 50)) % 2 == 0:
                    cv2.rectangle(frame, (i, j), (i + 50, j + 50), (255, 255, 255), -1)
        
        # Add timestamp
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        cv2.putText(
            frame, f"[TEST FRAME] {timestamp}",
            (50, 100), cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 255, 0), 3
        )
        
        # Add instructions
        cv2.putText(
            frame, "Simulated Camera Frame", (50, 500),
            cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 0), 2
        )
        
        return frame
    
    def save_photo(self, frame, uid: str) -> Optional[str]:
        """Save captured frame to disk."""
        try:
            photo_dir = Path("/app/photos")
            photo_dir.mkdir(parents=True, exist_ok=True)
            
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"attendance_{uid}_{timestamp}.jpg"
            filepath = photo_dir / filename
            
            cv2.imwrite(str(filepath), frame)
            logger.info(f"✓ Photo saved: {filepath}")
            return str(filepath)
        except Exception as e:
            logger.error(f"✗ Photo save error: {e}")
            return None

# ============================================================================
# MAIN ATTENDANCE SYSTEM
# ============================================================================

class AttendanceSystem:
    """Main attendance system orchestrator (TEST MODE)."""
    
    def __init__(self):
        """Initialize system components."""
        logger.info("Initializing Attendance System (TEST MODE)...")
        self.ui = AttendanceUI()
        self.nfc = NFCReader()
        self.camera = CameraManager()
        self.attendance_records = Path("/app/records/attendance.log")
        self.attendance_records.parent.mkdir(parents=True, exist_ok=True)
        logger.info("✓ System initialization complete")
    
    def log_attendance(self, card_uid: str, photo_path: Optional[str] = None):
        """Log attendance record to file."""
        try:
            with open(self.attendance_records, "a") as f:
                timestamp = datetime.now().isoformat()
                record = f"{timestamp} | Card: {card_uid} | Photo: {photo_path or 'N/A'}\n"
                f.write(record)
            logger.info(f"✓ Attendance logged: {card_uid}")
        except Exception as e:
            logger.error(f"✗ Error logging attendance: {e}")
    
    def process_card_scan(self):
        """Main workflow: scan card → capture photo → display → log."""
        try:
            # Show ready screen
            logger.info("Showing ready screen...")
            for _ in range(30):  # 3 seconds at ~10 FPS
                self.ui.draw_ready_screen()
                time.sleep(0.1)
            
            # Wait for NFC card
            logger.info("Waiting for NFC card...")
            card_uid = self.nfc.read_card(timeout=30)
            
            if not card_uid:
                logger.warning("No card detected, returning to ready state")
                self.ui.draw_error_screen("No Card Detected")
                return
            
            # Show processing screen
            logger.info(f"Card detected: {card_uid}")
            for _ in range(30):  # ~3 seconds
                self.ui.draw_processing_screen(card_uid)
                time.sleep(0.1)
            
            # Capture photo
            logger.info("Capturing photo...")
            frame = self.camera.capture_frame()
            
            if frame is None:
                logger.error("Failed to capture frame")
                self.ui.draw_error_screen("Camera Error")
                self.log_attendance(card_uid, None)
                return
            
            # Display photo for 5 seconds
            logger.info("Displaying photo...")
            self.ui.draw_photo_screen(frame)
            
            # Save photo to disk
            photo_path = self.camera.save_photo(frame, card_uid)
            
            # Log attendance
            self.log_attendance(card_uid, photo_path)
            logger.info(f"✓ Attendance process complete for {card_uid}")
            
        except Exception as e:
            logger.error(f"✗ Error processing card: {e}")
            self.ui.draw_error_screen("System Error")
    
    def run(self):
        """Main event loop."""
        logger.info("Starting main event loop...")
        logger.info("")
        logger.info("=" * 80)
        logger.info("TEST MODE: Application will auto-scan every few cycles")
        logger.info("Watch the Pygame window for the UI flow:")
        logger.info("  1. Ready screen (waiting for card)")
        logger.info("  2. Processing screen (card detected)")
        logger.info("  3. Photo display (showing captured image for 5s)")
        logger.info("  4. Return to ready")
        logger.info("")
        logger.info("Check logs: ./logs/debug.log")
        logger.info("Check photos: ./photos/")
        logger.info("Check records: ./records/attendance.log")
        logger.info("=" * 80)
        logger.info("")
        
        try:
            scan_count = 0
            while True:
                self.process_card_scan()
                scan_count += 1
                logger.info(f"Scan cycle {scan_count} complete. Waiting...")
                time.sleep(3)  # Wait before next cycle
        except KeyboardInterrupt:
            logger.info("Shutdown signal received")
        except Exception as e:
            logger.error(f"✗ Fatal error: {e}")
        finally:
            self.shutdown()
    
    def shutdown(self):
        """Clean shutdown."""
        logger.info("Shutting down...")
        self.ui.quit()
        logger.info("=" * 80)
        logger.info("ATTENDANCE SYSTEM STOPPED")
        logger.info("=" * 80)

# ============================================================================
# ENTRY POINT
# ============================================================================

if __name__ == "__main__":
    try:
        # Detect hardware (simulated)
        detect_hardware()
        
        # Run system
        system = AttendanceSystem()
        system.run()
    except Exception as e:
        logger.critical(f"✗ Uncaught exception: {e}", exc_info=True)
        sys.exit(1)
