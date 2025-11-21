"""
截圖 DSIC 外接儲存媒體監控系統 - 用圖片比對找到 icon 並截圖視窗 + icon 區域
"""
import time
import pyautogui
import os
from pywinauto import Application
from PIL import Image


def capture_dsic_tray_icon():
    """
    用圖片比對找到 DSIC icon，點擊開啟視窗，截取視窗和 icon 區域並拼接

    Returns:
        截圖檔案路徑，若失敗則返回 None
    """
    print("用圖片比對搜尋 DSIC icon...")

    icon_path = "dsic.png"
    images_dir = 'images'

    # 建立 images 目錄
    if not os.path.exists(images_dir):
        os.makedirs(images_dir)

    if not os.path.exists(icon_path):
        print(f"錯誤: 找不到 {icon_path}")
        return None

    icon_center = None
    dsic_win = None

    # 先點開隱藏圖示區域
    print("展開隱藏圖示區域...")
    try:
        app = Application(backend='uia').connect(class_name='Shell_TrayWnd')
        taskbar = app.window(class_name='Shell_TrayWnd')
        overflow_btn = taskbar.child_window(title="顯示隱藏的圖示", control_type="Button")
        overflow_btn.click()
        time.sleep(1)
        print("  已點開隱藏圖示區域")
    except Exception as e:
        print(f"  點開隱藏圖示失敗: {e}")

    # 用圖片比對找 icon
    print(f"搜尋 {icon_path}...")
    try:
        for conf in [0.9, 0.8, 0.7, 0.6, 0.5]:
            print(f"  嘗試 confidence={conf}...")
            location = pyautogui.locateOnScreen(icon_path, confidence=conf)
            if location:
                print(f"  找到 icon! 位置: {location}, confidence={conf}")
                icon_center = pyautogui.center(location)
                pyautogui.moveTo(icon_center.x, icon_center.y)
                print(f"  滑鼠移動到: ({icon_center.x}, {icon_center.y})")
                time.sleep(0.5)
                break
        if not icon_center:
            print("  所有 confidence 都找不到 icon")
    except Exception as e:
        import traceback
        print(f"  圖片比對失敗: {e}")
        traceback.print_exc()

    if not icon_center:
        pyautogui.press('escape')
        return None

    # 截圖視窗 + icon 區域
    print("截圖視窗 + icon 區域...")

    screen_width, screen_height = pyautogui.size()

    # 點擊 icon 開啟應用程式視窗
    pyautogui.click(icon_center.x, icon_center.y)
    time.sleep(1.5)

    # 截取應用程式視窗
    win_screenshot = None
    try:
        from pywinauto import Desktop
        desktop = Desktop(backend='uia')

        # 找 DSIC 相關視窗
        for win in desktop.windows():
            try:
                title = win.window_text()
                if 'DSIC' in title or '外接儲存' in title:
                    dsic_win = win
                    break
            except:
                pass

        if dsic_win:
            rect = dsic_win.rectangle()
            print(f"  找到視窗: {dsic_win.window_text()}")
            print(f"  視窗位置: ({rect.left}, {rect.top}, {rect.right}, {rect.bottom})")

            # 截取視窗
            win_screenshot = pyautogui.screenshot(region=(rect.left, rect.top, rect.width(), rect.height()))
            win_screenshot.save(os.path.join(images_dir, 'dsic_window.png'))
            print(f"  視窗截圖已儲存: dsic_window.png")
        else:
            print("  找不到 DSIC 視窗")
    except Exception as e:
        print(f"  截取視窗失敗: {e}")

    # 截取 icon 區域（右下角）
    icon_region_width = 800
    icon_region_height = 360
    icon_left = screen_width - icon_region_width
    icon_top = screen_height - icon_region_height

    icon_screenshot = pyautogui.screenshot(region=(icon_left, icon_top, icon_region_width, icon_region_height))
    icon_screenshot.save(os.path.join(images_dir, 'icon_area.png'))
    print(f"  Icon 區域截圖已儲存: icon_area.png")

    # 拼接兩張圖（上下排列）
    output_file = os.path.join(images_dir, '9-1.png')
    if win_screenshot:
        total_width = max(win_screenshot.width, icon_screenshot.width)
        total_height = win_screenshot.height + icon_screenshot.height + 10

        combined = Image.new('RGB', (total_width, total_height), (255, 255, 255))
        combined.paste(win_screenshot, (0, 0))
        combined.paste(icon_screenshot, (0, win_screenshot.height + 10))

        combined.save(output_file)
        print(f"  合併截圖已儲存: {output_file}")

        # 關閉 DSIC 視窗
        try:
            dsic_win.close()
            print("  已關閉 DSIC 視窗")
        except:
            pyautogui.press('escape')
    else:
        icon_screenshot.save(output_file)
        print(f"  截圖已儲存: {output_file}（僅 icon 區域）")

    # 關閉隱藏圖示區域
    pyautogui.press('escape')

    return output_file


if __name__ == "__main__":
    try:
        result = capture_dsic_tray_icon()
        if result:
            print(f"\n成功！截圖已儲存至: {result}")
        else:
            print("\n截圖失敗")
    except Exception as e:
        print(f"發生錯誤: {e}")
        import traceback
        traceback.print_exc()
