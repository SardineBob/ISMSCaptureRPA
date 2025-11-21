import subprocess
import time
import pyautogui
import pygetwindow as gw
import ctypes
import os
import glob
from pywinauto import Application

def find_symantec_exe():
    """
    自動搜尋賽門鐵克的執行檔路徑
    """
    # 可能的安裝路徑（Symantec Endpoint Protection 和 Norton）
    search_paths = [
        # Symantec Endpoint Protection
        r'C:\Program Files\Symantec\Symantec Endpoint Protection\**\SymCorpUI.exe',
        r'C:\Program Files (x86)\Symantec\Symantec Endpoint Protection\**\SymCorpUI.exe',
        r'C:\Program Files\Symantec\**\SymCorpUI.exe',
        r'C:\Program Files (x86)\Symantec\**\SymCorpUI.exe',
        # Norton
        r'C:\Program Files\Norton Security\**\uiStub.exe',
        r'C:\Program Files (x86)\Norton Security\**\uiStub.exe',
        r'C:\Program Files\NortonInstaller\**\uiStub.exe',
        # 其他可能的路徑
        r'C:\Program Files*\Symantec\**\*.exe',
    ]

    print("搜尋賽門鐵克安裝路徑...")

    # 優先搜尋 SymCorpUI.exe（SEP 主介面）
    for pattern in search_paths:
        matches = glob.glob(pattern, recursive=True)
        if matches:
            exe_path = matches[0]
            print(f"找到賽門鐵克: {exe_path}")
            return exe_path

    return None

def capture_symantec():
    """
    開啟賽門鐵克主畫面並截圖
    """
    print("正在開啟賽門鐵克...")

    # 賽門鐵克視窗可能的標題
    possible_titles = [
        'Symantec Endpoint Protection',
        'Symantec',
        '賽門鐵克',
        'Norton',
        'Norton Security',
        'Norton 360',
        'Norton AntiVirus',
        'SEP',
    ]

    symantec_window = None
    all_windows = gw.getAllWindows()

    # 先檢查是否已經有開啟的賽門鐵克視窗
    print("檢查是否已有開啟的賽門鐵克視窗...")
    for window in all_windows:
        if not window.title:
            continue
        for title in possible_titles:
            if title.lower() in window.title.lower():
                symantec_window = window
                print(f"找到已開啟的視窗: {window.title}")
                break
        if symantec_window:
            break

    # 如果沒有找到已開啟的視窗，嘗試啟動賽門鐵克
    if not symantec_window:
        # 搜尋賽門鐵克執行檔
        exe_path = find_symantec_exe()

        if not exe_path:
            print("找不到賽門鐵克安裝路徑")
            print("請確認賽門鐵克已安裝在系統中")
            return None

        # 啟動賽門鐵克（使用 ShellExecute 以管理員權限執行）
        try:
            print(f"正在啟動: {exe_path}")
            # 使用 ctypes 呼叫 ShellExecuteW 來執行（可以處理 UAC）
            result = ctypes.windll.shell32.ShellExecuteW(
                None,           # hwnd
                "runas",        # 使用管理員權限執行（會彈出 UAC 提示）
                exe_path,       # file
                None,           # parameters
                None,           # directory
                1               # show command (SW_SHOWNORMAL)
            )
            if result <= 32:
                print(f"啟動賽門鐵克失敗，錯誤代碼: {result}")
                return None
        except Exception as e:
            print(f"啟動賽門鐵克失敗: {e}")
            return None

        # 等待賽門鐵克視窗開啟（如有 UAC 認證視窗，請手動確認）
        print("等待賽門鐵克視窗開啟...")
        time.sleep(3)

        # 重新搜尋視窗
        all_windows = gw.getAllWindows()
        for window in all_windows:
            if not window.title:
                continue
            for title in possible_titles:
                if title.lower() in window.title.lower():
                    symantec_window = window
                    print(f"找到視窗: {window.title}")
                    break
            if symantec_window:
                break

    if not symantec_window:
        print("無法找到賽門鐵克視窗")
        print("目前開啟的視窗:")
        for w in gw.getAllWindows():
            if w.title:
                print(f"  - {w.title}")
        return None

    # 啟動並將視窗帶到前景
    print("將賽門鐵克視窗帶到前景...")

    try:
        symantec_window.activate()
    except:
        pass

    time.sleep(0.3)

    # 使用 Windows API 強制將視窗帶到前景
    user32 = ctypes.windll.user32
    hwnd = symantec_window._hWnd

    # 顯示視窗並還原（如果最小化）
    user32.ShowWindow(hwnd, 9)  # SW_RESTORE
    time.sleep(0.2)

    # 強制帶到前景
    user32.SetForegroundWindow(hwnd)
    time.sleep(0.5)

    # 點擊視窗確保取得焦點
    try:
        pyautogui.click(symantec_window.left + symantec_window.width // 2,
                        symantec_window.top + symantec_window.height // 2)
        time.sleep(0.3)
    except:
        pass

    # 取得視窗位置和大小
    left, top, width, height = symantec_window.left, symantec_window.top, symantec_window.width, symantec_window.height

    # 建立 images 目錄（如果不存在）
    images_dir = 'images'
    if not os.path.exists(images_dir):
        os.makedirs(images_dir)
        print(f"已建立目錄: {images_dir}")

    # 截圖主畫面
    print("正在截圖主畫面...")
    screenshot = pyautogui.screenshot(region=(left, top, width, height))
    filename1 = os.path.join(images_dir, '4-1.png')
    screenshot.save(filename1)
    print(f"截圖已儲存: {filename1}")

    # 使用 pywinauto 點擊「防網路和主機刺探利用 的選項」按鈕
    print("正在開啟防網路和主機刺探利用設定...")
    try:
        app = Application(backend='uia').connect(title_re='.*Symantec Endpoint Protection.*', timeout=5)
        main_win = app.window(title_re='.*Symantec Endpoint Protection.*')

        # 點擊「防網路和主機刺探利用 的選項」按鈕
        options_btn = main_win.child_window(title="防網路和主機刺探利用 的選項", control_type="Button")
        options_btn.click()
        print("已點擊選項按鈕")

        time.sleep(0.5)  # 等待選單出現

        # 用鍵盤選擇「變更設定」（選單第一項）
        pyautogui.press('down')  # 選擇第一項（變更設定）
        pyautogui.press('enter')  # 選擇第一項（變更設定）
        print("已選擇變更設定")

        time.sleep(1.5)  # 等待設定視窗開啟

        # 尋找並截圖設定視窗
        settings_windows = [w for w in gw.getAllWindows() if '防網路' in w.title or '入侵' in w.title or 'Intrusion' in w.title.lower()]
        if settings_windows:
            settings_win = settings_windows[0]
            print(f"找到設定視窗: {settings_win.title}")

            # 截圖設定視窗
            screenshot2 = pyautogui.screenshot(region=(settings_win.left, settings_win.top, settings_win.width, settings_win.height))
            filename2 = os.path.join(images_dir, '4-2.png')
            screenshot2.save(filename2)
            print(f"設定視窗截圖已儲存: {filename2}")

            # 關閉設定視窗
            settings_hwnd = settings_win._hWnd
            WM_CLOSE = 0x0010
            user32.PostMessageW(settings_hwnd, WM_CLOSE, 0, 0)
            time.sleep(0.5)
        else:
            print("找不到設定視窗，列出目前視窗:")
            for w in gw.getAllWindows():
                if w.title:
                    print(f"  - {w.title}")

        # 截圖 5-1: 病毒與間諜軟體防護的檢視日誌
        print("正在開啟病毒與間諜軟體防護的檢視日誌...")
        time.sleep(0.5)

        # 點擊「病毒和間諜軟體防護 的選項」按鈕
        virus_btn = main_win.child_window(title="病毒和間諜軟體防護 的選項", control_type="Button")
        virus_btn.click()
        print("已點擊病毒和間諜軟體防護選項按鈕")

        time.sleep(0.5)  # 等待選單出現

        # 按三次 down 後按 enter（選擇檢視日誌）
        pyautogui.press('down')
        pyautogui.press('down')
        pyautogui.press('down')
        pyautogui.press('enter')
        print("已選擇檢視日誌")

        time.sleep(1.5)  # 等待日誌視窗開啟

        # 尋找並截圖日誌視窗
        log_windows = [w for w in gw.getAllWindows() if '日誌' in w.title or 'Log' in w.title]
        if log_windows:
            log_win = log_windows[0]
            print(f"找到日誌視窗: {log_win.title}")

            # 截圖日誌視窗
            screenshot3 = pyautogui.screenshot(region=(log_win.left, log_win.top, log_win.width, log_win.height))
            filename3 = os.path.join(images_dir, '5-1.png')
            screenshot3.save(filename3)
            print(f"日誌視窗截圖已儲存: {filename3}")

            # 關閉日誌視窗
            log_hwnd = log_win._hWnd
            WM_CLOSE = 0x0010
            user32.PostMessageW(log_hwnd, WM_CLOSE, 0, 0)
            time.sleep(0.5)
        else:
            print("找不到日誌視窗，列出目前視窗:")
            for w in gw.getAllWindows():
                if w.title:
                    print(f"  - {w.title}")

    except Exception as e:
        print(f"開啟設定視窗時發生錯誤: {e}")

    # 關閉主視窗
    try:
        print("正在關閉賽門鐵克視窗...")
        WM_CLOSE = 0x0010
        user32.PostMessageW(hwnd, WM_CLOSE, 0, 0)
        time.sleep(0.5)
    except:
        print("無法自動關閉視窗，請手動關閉")

    return filename1

if __name__ == "__main__":
    try:
        result = capture_symantec()
        if result:
            print(f"成功！截圖已儲存至: {result}")
        else:
            print("截圖失敗")
    except Exception as e:
        print(f"發生錯誤: {e}")
        import traceback
        traceback.print_exc()
