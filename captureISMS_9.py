"""
截圖資料夾 - 開啟下載、資源回收桶、C:\temp 並截圖
"""
import time
import pyautogui
import subprocess
import os
from pywinauto import Application


def capture_folder(folder_path, output_filename):
    """
    開啟資料夾並截圖

    Args:
        folder_path: 資料夾路徑或特殊路徑
        output_filename: 輸出檔名

    Returns:
        截圖檔案路徑，若失敗則返回 None
    """
    images_dir = 'images'

    # 建立 images 目錄
    if not os.path.exists(images_dir):
        os.makedirs(images_dir)

    print(f"開啟資料夾: {folder_path}")

    # 檢查資料夾是否存在（非 shell: 路徑才檢查）
    if not folder_path.startswith('shell:') and not os.path.exists(folder_path):
        print(f"資料夾不存在，略過: {folder_path}")
        return None

    # 開啟檔案總管
    try:
        subprocess.Popen(['explorer.exe', folder_path])
        time.sleep(2)  # 等待視窗開啟
    except Exception as e:
        print(f"開啟資料夾失敗: {e}")
        return None

    # 找到檔案總管視窗
    explorer_win = None
    try:
        # 根據不同路徑找視窗
        if folder_path == 'shell:RecycleBinFolder':
            app = Application(backend='uia').connect(title_re='.*資源回收筒.*', timeout=5)
        elif folder_path == 'shell:Downloads':
            app = Application(backend='uia').connect(title_re='.*下載.*', timeout=5)
        else:
            # 一般資料夾用資料夾名稱，加 found_index=0 避免多個匹配
            folder_name = os.path.basename(folder_path)
            if folder_name:
                app = Application(backend='uia').connect(title_re=f'.*{folder_name}.*', timeout=5, found_index=0)
            else:
                app = Application(backend='uia').connect(class_name='CabinetWClass', timeout=5)

        explorer_win = app.top_window()
        explorer_win.set_focus()
        time.sleep(0.3)

        # 調整視窗大小為 800x600
        try:
            explorer_win.restore()
            time.sleep(0.2)
            # 使用 win32gui 強制調整大小
            import win32gui
            hwnd = explorer_win.handle
            win32gui.MoveWindow(hwnd, 100, 100, 800, 600, True)
            time.sleep(0.3)
        except Exception as resize_err:
            print(f"調整視窗大小失敗: {resize_err}")

        # 取得視窗位置
        rect = explorer_win.rectangle()
        print(f"找到視窗: {explorer_win.window_text()}")
        print(f"視窗位置: ({rect.left}, {rect.top}, {rect.right}, {rect.bottom})")

        # 截圖視窗
        screenshot = pyautogui.screenshot(region=(rect.left, rect.top, rect.width(), rect.height()))
        output_file = os.path.join(images_dir, output_filename)
        screenshot.save(output_file)
        print(f"截圖已儲存: {output_file}")

        # 關閉視窗
        try:
            explorer_win.close()
            print("已關閉視窗")
        except:
            # 備用：用快捷鍵關閉
            pyautogui.hotkey('alt', 'F4')
            print("已用 Alt+F4 關閉視窗")
        time.sleep(0.5)

        return output_file

    except Exception as e:
        print(f"截圖失敗: {e}")
        # 嘗試關閉任何開啟的視窗
        try:
            if explorer_win:
                explorer_win.close()
            else:
                pyautogui.hotkey('alt', 'F4')
        except:
            pyautogui.hotkey('alt', 'F4')
        time.sleep(0.3)
        return None


def capture_folders():
    """
    截圖三個資料夾：下載、資源回收桶、C:\temp

    Returns:
        成功截圖的檔案路徑列表
    """
    results = []

    # 資料夾列表: (路徑, 輸出檔名)
    folders = [
        ('shell:Downloads', '10-1.png'),
        ('shell:RecycleBinFolder', '10-2.png'),
        (r'C:\temp', '10-3.png'),
    ]

    for folder_path, output_filename in folders:
        print(f"\n{'=' * 40}")
        result = capture_folder(folder_path, output_filename)
        if result:
            results.append(result)

    return results


if __name__ == "__main__":
    try:
        results = capture_folders()
        print(f"\n{'=' * 40}")
        print(f"完成！成功截圖 {len(results)} 個資料夾")
        for r in results:
            print(f"  - {r}")
    except Exception as e:
        print(f"發生錯誤: {e}")
        import traceback
        traceback.print_exc()
