"""
測試腳本：用圖片比對找到 DSIC icon 並截圖
"""
import time
import pyautogui
import os
from pywinauto import Application


def find_dsic_icon_by_image():
    """用圖片比對找 DSIC icon"""
    print("=" * 60)
    print("用圖片比對搜尋 DSIC icon...")
    print("=" * 60)

    icon_path = "dsic.png"

    if not os.path.exists(icon_path):
        print(f"錯誤: 找不到 {icon_path}")
        return None

    # 先點開隱藏圖示區域
    print("\n[展開隱藏圖示區域]")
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
    print(f"\n[搜尋 {icon_path}]")
    try:
        # 先降低 confidence 試試
        for conf in [0.9, 0.8, 0.7, 0.6, 0.5]:
            print(f"  嘗試 confidence={conf}...")
            location = pyautogui.locateOnScreen(icon_path, confidence=conf)
            if location:
                print(f"  找到 icon! 位置: {location}, confidence={conf}")
                # 移動滑鼠到 icon 中心
                center = pyautogui.center(location)
                pyautogui.moveTo(center.x, center.y)
                print(f"  滑鼠移動到: ({center.x}, {center.y})")

                time.sleep(2)  # 等待 tooltip 顯示
                return center
        print("  所有 confidence 都找不到 icon")
    except Exception as e:
        import traceback
        print(f"  圖片比對失敗: {e}")
        traceback.print_exc()

    # 關閉隱藏圖示區域
    pyautogui.press('escape')
    return None

def screenshot_window_and_icon(icon_center):
    """截取應用程式視窗和 icon 區域，拼接成一張圖"""
    from PIL import Image

    print("\n" + "=" * 60)
    print("截圖視窗 + icon 區域...")
    print("=" * 60)

    screen_width, screen_height = pyautogui.size()

    # 建立 images 目錄
    images_dir = 'images'
    if not os.path.exists(images_dir):
        os.makedirs(images_dir)

    # 點擊 icon 開啟應用程式視窗
    if icon_center:
        pyautogui.click(icon_center.x, icon_center.y)
        time.sleep(1.5)  # 等待視窗開啟

    # 截取應用程式視窗（嘗試找到新開的視窗）
    try:
        from pywinauto import Desktop
        desktop = Desktop(backend='uia')

        # 找 DSIC 相關視窗
        dsic_win = None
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
            win_screenshot = None
    except Exception as e:
        print(f"  截取視窗失敗: {e}")
        win_screenshot = None

    # 截取 icon 區域（右下角）
    icon_region_width = 800
    icon_region_height = 360
    icon_left = screen_width - icon_region_width
    icon_top = screen_height - icon_region_height

    icon_screenshot = pyautogui.screenshot(region=(icon_left, icon_top, icon_region_width, icon_region_height))
    icon_screenshot.save(os.path.join(images_dir, 'icon_area.png'))
    print(f"  Icon 區域截圖已儲存: icon_area.png")

    # 拼接兩張圖（上下排列）
    if win_screenshot:
        # 計算拼接後的大小
        total_width = max(win_screenshot.width, icon_screenshot.width)
        total_height = win_screenshot.height + icon_screenshot.height + 10  # 10px 間距

        combined = Image.new('RGB', (total_width, total_height), (255, 255, 255))
        combined.paste(win_screenshot, (0, 0))
        combined.paste(icon_screenshot, (0, win_screenshot.height + 10))

        combined.save(os.path.join(images_dir, '9-1.png'))
        print(f"  合併截圖已儲存: 9-1.png")

        # 關閉 DSIC 視窗
        try:
            dsic_win.close()
            print("  已關閉 DSIC 視窗")
        except:
            pyautogui.press('escape')
    else:
        # 只有 icon 區域
        icon_screenshot.save(os.path.join(images_dir, '9-1.png'))
        print(f"  截圖已儲存: 9-1.png（僅 icon 區域）")

    # 關閉隱藏圖示區域
    pyautogui.press('escape')

    return os.path.join(images_dir, '9-1.png')


def screenshot_taskbar_right():
    """截圖工作列右側區域"""
    print("\n" + "=" * 60)
    print("截圖工作列右側...")
    print("=" * 60)

    # 取得螢幕大小
    screen_width, screen_height = pyautogui.size()

    # 工作列右側區域（大約右邊 800 像素，高度 360 像素）
    region_width = 800
    region_height = 360
    left = screen_width - region_width
    top = screen_height - region_height

    # 建立 images 目錄
    images_dir = 'images'
    if not os.path.exists(images_dir):
        os.makedirs(images_dir)

    # 截圖
    screenshot = pyautogui.screenshot(region=(left, top, region_width, region_height))
    filename = os.path.join(images_dir, 'test_taskbar_right.png')
    screenshot.save(filename)
    print(f"截圖已儲存: {filename}")
    print(f"區域: left={left}, top={top}, width={region_width}, height={region_height}")

    return filename

if __name__ == "__main__":
    try:
        # 用圖片比對找 DSIC icon
        found = find_dsic_icon_by_image()

        if found:
            print(f"\n成功找到 icon!")
            # 截取視窗 + icon 區域並拼接
            screenshot_window_and_icon(found)
        else:
            print(f"\n未找到 icon")
            # 只截圖工作列右側
            screenshot_taskbar_right()

    except Exception as e:
        print(f"發生錯誤: {e}")
        import traceback
        traceback.print_exc()
