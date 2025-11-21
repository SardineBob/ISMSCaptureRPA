"""
截圖 DSIC 監控日誌 - 開啟 DsicWatchService.log 並截圖
"""
import time
import pyautogui
import subprocess
import os
from pywinauto import Application


def capture_dsic_log():
    """
    開啟 DSIC 監控日誌檔案並截圖

    Returns:
        截圖檔案路徑，若失敗則返回 None
    """
    log_path = r"C:\DSIC\DSIC外接儲存媒體監控系統\DsicWatchService.log"
    images_dir = 'images'

    # 建立 images 目錄
    if not os.path.exists(images_dir):
        os.makedirs(images_dir)

    # 檢查檔案是否存在
    if not os.path.exists(log_path):
        print(f"錯誤: 找不到日誌檔案 {log_path}")
        return None

    print(f"開啟日誌檔案: {log_path}")

    # 用記事本開啟
    try:
        subprocess.Popen(['notepad.exe', log_path])
        time.sleep(1.5)  # 等待視窗開啟
    except Exception as e:
        print(f"開啟檔案失敗: {e}")
        return None

    # 找到記事本視窗
    notepad_win = None
    try:
        app = Application(backend='uia').connect(title_re='.*DsicWatchService.*', timeout=5)
        notepad_win = app.top_window()
        notepad_win.set_focus()
        time.sleep(0.5)

        # 取得視窗位置
        rect = notepad_win.rectangle()
        print(f"找到視窗: {notepad_win.window_text()}")
        print(f"視窗位置: ({rect.left}, {rect.top}, {rect.right}, {rect.bottom})")

        # 截圖視窗
        screenshot = pyautogui.screenshot(region=(rect.left, rect.top, rect.width(), rect.height()))
        output_file = os.path.join(images_dir, '9-2.png')
        screenshot.save(output_file)
        print(f"截圖已儲存: {output_file}")

        # 關閉視窗
        notepad_win.close()
        print("已關閉記事本視窗")

        return output_file

    except Exception as e:
        print(f"截圖失敗: {e}")
        # 嘗試關閉任何開啟的記事本
        try:
            if notepad_win:
                notepad_win.close()
        except:
            pass
        return None


if __name__ == "__main__":
    try:
        result = capture_dsic_log()
        if result:
            print(f"\n成功！截圖已儲存至: {result}")
        else:
            print("\n截圖失敗")
    except Exception as e:
        print(f"發生錯誤: {e}")
        import traceback
        traceback.print_exc()
