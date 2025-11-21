import subprocess
import time
import pyautogui
import pygetwindow as gw
import ctypes
import os

def find_7zip_exe():
    """
    搜尋 7-Zip 安裝路徑
    """
    possible_paths = [
        r'C:\Program Files\7-Zip\7zFM.exe',
        r'C:\Program Files (x86)\7-Zip\7zFM.exe',
    ]

    for path in possible_paths:
        if os.path.exists(path):
            return path

    return None

def capture_7zip_about():
    """
    開啟 7-Zip 的「關於」視窗並截圖
    如果 7-Zip 未安裝則略過
    """
    # 檢查 7-Zip 是否安裝
    exe_path = find_7zip_exe()
    if not exe_path:
        print("7-Zip 未安裝，略過此步驟")
        return None

    print(f"找到 7-Zip: {exe_path}")
    print("正在開啟 7-Zip File Manager...")

    # 啟動 7-Zip
    subprocess.Popen([exe_path])
    time.sleep(1.5)

    # 尋找 7-Zip 視窗
    zip_window = None
    for window in gw.getAllWindows():
        if window.title and '7-zip' in window.title.lower():
            zip_window = window
            print(f"找到視窗: {window.title}")
            break

    if not zip_window:
        print("找不到 7-Zip 視窗")
        return None

    # 啟動視窗
    user32 = ctypes.windll.user32
    hwnd = zip_window._hWnd

    try:
        zip_window.activate()
    except:
        pass
    time.sleep(0.2)

    user32.ShowWindow(hwnd, 9)  # SW_RESTORE
    time.sleep(0.2)
    user32.SetForegroundWindow(hwnd)
    time.sleep(0.3)

    # 開啟「關於」對話框 (Alt+H → A)
    print("開啟關於對話框...")
    pyautogui.hotkey('alt', 'h')
    time.sleep(0.3)
    pyautogui.press('a')
    time.sleep(0.5)

    # 尋找「關於」視窗
    about_window = None
    for window in gw.getAllWindows():
        if window.title and ('about' in window.title.lower() or '關於' in window.title):
            about_window = window
            print(f"找到關於視窗: {window.title}")
            break

    if not about_window:
        print("找不到關於視窗，嘗試截圖主視窗")
        about_window = zip_window

    # 取得視窗位置和大小
    left, top, width, height = about_window.left, about_window.top, about_window.width, about_window.height

    # 建立 images 目錄
    images_dir = 'images'
    if not os.path.exists(images_dir):
        os.makedirs(images_dir)

    # 截圖
    print("正在截圖...")
    screenshot = pyautogui.screenshot(region=(left, top, width, height))
    filename = os.path.join(images_dir, '8-3.png')
    screenshot.save(filename)
    print(f"截圖已儲存: {filename}")

    # 關閉「關於」視窗
    try:
        pyautogui.press('enter')  # 或 Escape 關閉對話框
        time.sleep(0.3)
    except:
        pass

    # 關閉 7-Zip 主視窗
    try:
        print("正在關閉 7-Zip 視窗...")
        pyautogui.hotkey('alt', 'F4')
        time.sleep(0.5)
    except:
        print("無法自動關閉視窗，請手動關閉")

    return filename

if __name__ == "__main__":
    try:
        result = capture_7zip_about()
        if result:
            print(f"成功！截圖已儲存至: {result}")
        else:
            print("截圖未執行（7-Zip 未安裝或發生錯誤）")
    except Exception as e:
        print(f"發生錯誤: {e}")
        import traceback
        traceback.print_exc()
