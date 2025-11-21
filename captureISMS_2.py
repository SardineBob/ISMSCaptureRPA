import subprocess
import time
import pyautogui
import pygetwindow as gw
import ctypes
import os

def capture_screensaver_settings():
    """
    Open Screen Saver settings window and take a screenshot
    """
    print("Opening Screen Saver settings...")

    # Method 1: Use control.exe to open screen saver settings
    # This is the most reliable way to open screen saver settings on Windows
    try:
        subprocess.Popen(['control.exe', 'desk.cpl,,1'])
        print("Screen Saver settings command executed")
    except Exception as e:
        print(f"Failed to open screen saver settings: {e}")
        return None

    # Wait for the window to open
    time.sleep(2)

    # Find the Screen Saver Settings window
    # Common window titles for screen saver settings
    possible_titles = [
        '螢幕保護裝置設定',  # Traditional Chinese
        '屏幕保护程序设置',  # Simplified Chinese
        'Screen Saver Settings',  # English
        '畫面保護裝置設定',  # Alternative Traditional Chinese
        '螢幕保護',
        'Screen Saver'
    ]

    screensaver_window = None

    # Try to find the window by checking all windows
    print("Searching for Screen Saver Settings window...")
    all_windows = gw.getAllWindows()

    for window in all_windows:
        window_title = window.title.lower()
        # Check if any of the possible titles are in the window title
        for possible_title in possible_titles:
            if possible_title.lower() in window_title or 'screen saver' in window_title or '螢幕保護' in window_title:
                screensaver_window = window
                print(f"Found window: {window.title}")
                break
        if screensaver_window:
            break

    if not screensaver_window:
        print("Cannot find Screen Saver Settings window")
        print("Available windows:")
        for w in all_windows:
            if w.title:  # Only print windows with titles
                print(f"  - {w.title}")
        return None

    # Activate and bring window to front
    print("Activating Screen Saver Settings window...")

    try:
        screensaver_window.activate()
    except:
        pass

    time.sleep(0.3)

    # Use Windows API to force foreground
    user32 = ctypes.windll.user32
    hwnd = screensaver_window._hWnd

    # Show window and restore if minimized
    user32.ShowWindow(hwnd, 9)  # SW_RESTORE
    time.sleep(0.2)

    # Force to foreground
    user32.SetForegroundWindow(hwnd)
    time.sleep(0.5)

    # Click on the window to ensure focus
    try:
        pyautogui.click(screensaver_window.left + screensaver_window.width // 2,
                        screensaver_window.top + screensaver_window.height // 2)
        time.sleep(0.3)
    except:
        pass

    # Get window position and size
    left, top, width, height = screensaver_window.left, screensaver_window.top, screensaver_window.width, screensaver_window.height

    # Take screenshot
    print("Taking screenshot...")
    screenshot = pyautogui.screenshot(region=(left, top, width, height))

    # Create images directory if it doesn't exist
    images_dir = 'images'
    if not os.path.exists(images_dir):
        os.makedirs(images_dir)
        print(f"Created directory: {images_dir}")

    # Save screenshot with fixed filename
    filename = os.path.join(images_dir, '2-1.png')
    screenshot.save(filename)
    print(f"Screenshot saved as: {filename}")

    # Close the window
    try:
        print("Closing Screen Saver Settings window...")
        pyautogui.hotkey('alt', 'F4')
        time.sleep(0.5)
    except:
        print("Failed to close window automatically, please close it manually")

    return filename

if __name__ == "__main__":
    try:
        result = capture_screensaver_settings()
        if result:
            print(f"Success! Screenshot saved to: {result}")
        else:
            print("Failed to capture screenshot")
    except Exception as e:
        print(f"Error occurred: {e}")
        import traceback
        traceback.print_exc()
