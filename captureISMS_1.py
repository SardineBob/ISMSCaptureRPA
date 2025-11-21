import subprocess
import time
import pyautogui
import pygetwindow as gw
import ctypes
import getpass
import os
import pyperclip

def execute_cmd_and_screenshot(command, output_filename, scroll_to_top=False, wait_time=2):
    """
    在已開啟的 CMD 視窗中執行指令並截圖

    Args:
        command: 要執行的指令
        output_filename: 輸出的截圖檔名（如 '1-1.png'）
        scroll_to_top: 是否在截圖前將視窗捲到最上面
        wait_time: 等待指令執行的時間（秒）

    Returns:
        截圖檔案路徑
    """
    # Find CMD window
    cmd_windows = [w for w in gw.getAllWindows() if 'ISMSCapture' in w.title]
    if not cmd_windows:
        print("Cannot find CMD window")
        return None

    cmd_window = cmd_windows[-1]
    user32 = ctypes.windll.user32
    hwnd = cmd_window._hWnd

    # Activate window
    try:
        cmd_window.activate()
    except:
        pass
    time.sleep(0.2)

    user32.SetForegroundWindow(hwnd)
    time.sleep(0.3)

    # 先執行cls清空版面
    print(f"執行指令: cls")
    pyperclip.copy("cls")
    pyautogui.hotkey('ctrl', 'v')
    time.sleep(0.2)
    pyautogui.press('enter')

    # 使用剪貼簿貼上指令
    print(f"執行指令: {command}")
    pyperclip.copy(command)
    pyautogui.hotkey('ctrl', 'v')
    time.sleep(0.2)
    pyautogui.press('enter')

    # Wait for command execution
    time.sleep(wait_time)

    # 如果需要捲到最上面
    if scroll_to_top:
        pyautogui.scroll(3000)   # 正數 = 往上捲
        time.sleep(0.3)

    # Get window position and size
    left, top, width, height = cmd_window.left, cmd_window.top, cmd_window.width, cmd_window.height

    # Take screenshot
    print("Taking screenshot...")
    screenshot = pyautogui.screenshot(region=(left, top, width, height))

    # Create images directory if it doesn't exist
    images_dir = 'images'
    if not os.path.exists(images_dir):
        os.makedirs(images_dir)

    # Save screenshot
    filename = os.path.join(images_dir, output_filename)
    screenshot.save(filename)
    print(f"Screenshot saved as: {filename}")

    return filename


def capture_cmd_output():
    """
    Open CMD window, execute commands and take screenshots
    """
    username = getpass.getuser()
    print(f"Current user: {username}")

    # Launch CMD window
    print("Launching CMD window...")
    subprocess.Popen('cmd.exe /k title ISMSCapture', creationflags=subprocess.CREATE_NEW_CONSOLE)
    time.sleep(1.5)

    # Find and activate CMD window
    cmd_windows = [w for w in gw.getAllWindows() if 'ISMSCapture' in w.title]
    if not cmd_windows:
        print("Cannot find CMD window")
        return None

    cmd_window = cmd_windows[-1]
    user32 = ctypes.windll.user32
    hwnd = cmd_window._hWnd

    try:
        cmd_window.activate()
    except:
        pass
    time.sleep(0.3)

    user32.ShowWindow(hwnd, 9)
    time.sleep(0.2)
    user32.SetForegroundWindow(hwnd)
    time.sleep(0.3)

    pyautogui.click(cmd_window.left + cmd_window.width // 2,
                    cmd_window.top + cmd_window.height // 2)
    time.sleep(0.3)

    # 執行第一個指令並截圖
    filename1 = execute_cmd_and_screenshot(f'net user {username}', '1-1.png')

    # 執行第二個指令並截圖（先清空畫面，執行後捲到最上面）
    filename2 = execute_cmd_and_screenshot('systeminfo', '8-1.png', scroll_to_top=True, wait_time=5)

    return filename1

if __name__ == "__main__":
    try:
        capture_cmd_output()
    except Exception as e:
        print(f"Error occurred: {e}")
        import traceback
        traceback.print_exc()
