import time
import pyautogui
import pygetwindow as gw
import ctypes
import os

def capture_windows_update_history():
    """
    開啟 Windows Update 更新紀錄並截圖
    """
    print("正在開啟 Windows Update 更新紀錄...")

    # 用 ms-settings 開啟更新紀錄頁面
    os.startfile('ms-settings:windowsupdate-history')
    time.sleep(2)

    # 尋找設定視窗
    possible_titles = ['設定', 'Settings', 'Windows Update', '更新紀錄']
    settings_window = None

    for window in gw.getAllWindows():
        if not window.title:
            continue
        for title in possible_titles:
            if title.lower() in window.title.lower():
                settings_window = window
                print(f"找到視窗: {window.title}")
                break
        if settings_window:
            break

    if not settings_window:
        print("找不到設定視窗")
        print("目前開啟的視窗:")
        for w in gw.getAllWindows():
            if w.title:
                print(f"  - {w.title}")
        return None

    # 啟動視窗
    try:
        settings_window.activate()
    except:
        pass
    time.sleep(0.3)

    user32 = ctypes.windll.user32
    hwnd = settings_window._hWnd

    user32.ShowWindow(hwnd, 9)  # SW_RESTORE
    time.sleep(0.2)
    user32.SetForegroundWindow(hwnd)
    time.sleep(0.3)

    # 調整視窗大小
    print("調整視窗大小...")
    settings_window.resizeTo(1024, 768)
    time.sleep(0.3)

    # 取得視窗位置和大小
    left, top, width, height = settings_window.left, settings_window.top, settings_window.width, settings_window.height

    # 建立 images 目錄
    images_dir = 'images'
    if not os.path.exists(images_dir):
        os.makedirs(images_dir)

    # 截圖
    print("正在截圖...")
    screenshot = pyautogui.screenshot(region=(left, top, width, height))
    filename = os.path.join(images_dir, '8-2.png')
    screenshot.save(filename)
    print(f"截圖已儲存: {filename}")

    # 關閉視窗
    try:
        print("正在關閉視窗...")
        pyautogui.hotkey('alt', 'F4')
        time.sleep(0.5)
    except:
        print("無法自動關閉視窗，請手動關閉")

    return filename

if __name__ == "__main__":
    try:
        result = capture_windows_update_history()
        if result:
            print(f"成功！截圖已儲存至: {result}")
        else:
            print("截圖失敗")
    except Exception as e:
        print(f"發生錯誤: {e}")
        import traceback
        traceback.print_exc()
