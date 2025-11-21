import subprocess
import time
import pyautogui
import pygetwindow as gw
import ctypes
import os

def capture_programs_features():
    """
    Open Programs and Features window and take a screenshot
    """
    print("Opening Programs and Features...")

    # Use control.exe to open Programs and Features
    # appwiz.cpl is the control panel item for Programs and Features
    try:
        subprocess.Popen(['control.exe', 'appwiz.cpl'])
        print("Programs and Features command executed")
    except Exception as e:
        print(f"Failed to open Programs and Features: {e}")
        return None

    # Wait for the window to open and load the program list
    # Programs and Features may take longer to load
    print("Waiting for window to load...")
    time.sleep(4)

    # Find the Programs and Features window
    # Common window titles for Programs and Features
    possible_titles = [
        '程式和功能',  # Traditional Chinese (Taiwan)
        '程式與功能',  # Traditional Chinese (alternative)
        '程序和功能',  # Simplified Chinese
        'Programs and Features',  # English
        'Uninstall or change a program',  # English (alternative)
        '解除安裝或變更程式',  # Traditional Chinese (alternative)
    ]

    programs_window = None

    # Try to find the window by checking all windows
    print("Searching for Programs and Features window...")
    all_windows = gw.getAllWindows()

    # First, try to find by exact match or partial match
    for window in all_windows:
        if not window.title:
            continue

        window_title = window.title

        # Check if any of the possible titles are in the window title
        for possible_title in possible_titles:
            if possible_title in window_title or possible_title.lower() in window_title.lower():
                programs_window = window
                print(f"Found window: {window.title}")
                break

        if programs_window:
            break

    # If not found, try to find Control Panel window (might contain Programs and Features)
    if not programs_window:
        print("Trying to find Control Panel window...")
        for window in all_windows:
            if not window.title:
                continue

            window_title_lower = window.title.lower()
            if 'control panel' in window_title_lower or '控制台' in window.title or '控制面板' in window.title:
                # Check if it's the right control panel window
                # Usually Programs and Features is inside Control Panel
                programs_window = window
                print(f"Found Control Panel window: {window.title}")
                break

    if not programs_window:
        print("Cannot find Programs and Features window")
        print("Available windows:")
        for w in all_windows:
            if w.title:  # Only print windows with titles
                print(f"  - {w.title}")
        return None

    # Activate and bring window to front
    print("Activating Programs and Features window...")

    try:
        programs_window.activate()
    except:
        pass

    time.sleep(0.3)

    # Use Windows API to force foreground
    user32 = ctypes.windll.user32
    hwnd = programs_window._hWnd

    # Show window and restore if minimized
    user32.ShowWindow(hwnd, 9)  # SW_RESTORE
    time.sleep(0.2)

    # Force to foreground
    user32.SetForegroundWindow(hwnd)
    time.sleep(0.5)

    # Click on the window to ensure focus
    try:
        pyautogui.click(programs_window.left + programs_window.width // 2,
                        programs_window.top + programs_window.height // 2)
        time.sleep(0.5)
    except:
        pass

    # Wait a bit more for the program list to fully load
    print("Waiting for program list to load...")
    time.sleep(1)

    # Get window position and size
    left, top, width, height = programs_window.left, programs_window.top, programs_window.width, programs_window.height

    # Take screenshot
    print("Taking screenshot...")
    screenshot = pyautogui.screenshot(region=(left, top, width, height))

    # Create images directory if it doesn't exist
    images_dir = 'images'
    if not os.path.exists(images_dir):
        os.makedirs(images_dir)
        print(f"Created directory: {images_dir}")

    # Save screenshot with fixed filename
    filename = os.path.join(images_dir, '3-1.png')
    screenshot.save(filename)
    print(f"Screenshot saved as: {filename}")

    # Close the window
    try:
        print("Closing Programs and Features window...")
        pyautogui.hotkey('alt', 'F4')
        time.sleep(0.5)
    except:
        print("Failed to close window automatically, please close it manually")

    return filename

if __name__ == "__main__":
    try:
        result = capture_programs_features()
        if result:
            print(f"Success! Screenshot saved to: {result}")
        else:
            print("Failed to capture screenshot")
    except Exception as e:
        print(f"Error occurred: {e}")
        import traceback
        traceback.print_exc()
