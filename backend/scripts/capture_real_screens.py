import os
import subprocess
import time
from PIL import Image

STATIC_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "static", "screenshots")
os.makedirs(STATIC_DIR, exist_ok=True)

def adb(cmd):
    full_cmd = f"adb.exe {cmd}"
    res = subprocess.run(full_cmd, shell=True, capture_output=True, text=True)
    return res

def tap(x, y, delay=1.2):
    print(f"Tapping ({x}, {y})...")
    adb(f"shell input tap {x} {y}")
    time.sleep(delay)

def capture(target_filename):
    remote_path = f"/sdcard/{target_filename}"
    local_path = os.path.join(STATIC_DIR, target_filename)

    # Clean old remote file
    adb(f"shell rm -f {remote_path}")
    # Capture on device
    res_cap = adb(f"shell screencap -p {remote_path}")
    if res_cap.returncode != 0:
        print(f"Error capturing {target_filename}: {res_cap.stderr}")
        return False
    # Pull binary to local disk
    res_pull = adb(f"pull {remote_path} \"{local_path}\"")
    if res_pull.returncode != 0:
        print(f"Error pulling {target_filename}: {res_pull.stderr}")
        return False
    # Remove remote
    adb(f"shell rm -f {remote_path}")

    # Verify PNG validity
    try:
        with open(local_path, "rb") as f:
            header = f.read(8)
            if header != b"\x89PNG\r\n\x1a\n":
                print(f"ERROR: {target_filename} header invalid: {header}")
                return False
        im = Image.open(local_path)
        print(f"SUCCESS: Captured {target_filename} -> size={im.size}, format={im.format}, file_size={os.path.getsize(local_path)} bytes")
        return True
    except Exception as e:
        print(f"ERROR verifying {target_filename}: {e}")
        return False

def main():
    print("=== BJ JEWELLERS REAL PHYSICAL SCREENSHOT CAPTURE ===")

    # 1. Capture Live Rates (Bottom Nav 1)
    tap(100, 2300, delay=1.5)
    capture("screen_live_rates.png")

    # 2. Capture Historical Charts (Bottom Nav 2)
    tap(320, 2300, delay=2.0)
    capture("screen_charts.png")

    # 3. Capture Offline Calculator (Bottom Nav 3)
    tap(540, 2300, delay=1.5)
    # Type some sample calculation into calculator for realistic showcase
    tap(250, 1600, delay=0.3) # tap a number
    tap(540, 1600, delay=0.3)
    capture("screen_calculator.png")

    # 4. Capture Contact & Enterprise Profile (Bottom Nav 4)
    tap(760, 2300, delay=1.5)
    capture("screen_contact.png")

    # 5. Open Navigation Drawer / Hamburger (x=75, y=211)
    tap(75, 211, delay=1.5)
    # Inside drawer or menu, tap Settings (around y=600 or check items)
    # First let's capture drawer / menu if needed
    # Tap Settings inside drawer (typically item 2 or 3)
    tap(300, 500, delay=1.5)
    capture("screen_settings.png")

    # 6. For AI Market Outlook:
    # Let's return to Charts or Home, and navigate to AI Outlook
    tap(75, 211, delay=1.2) # tap back or menu
    # Let's tap Rate History / Outlook
    tap(300, 400, delay=1.5)
    capture("screen_ai_outlook.png")

    # Return to Home (Live Rates)
    tap(100, 2300, delay=1.0)
    print("All captures completed.")

if __name__ == "__main__":
    main()
