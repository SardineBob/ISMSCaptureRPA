"""
測試腳本：列出賽門鐵克視窗的所有 UI 控制項
"""
from pywinauto import Application
import pygetwindow as gw

# 用 pygetwindow 確認視窗存在
print("使用 pygetwindow 列出視窗:")
print("=" * 60)
for w in gw.getAllWindows():
    if w.title and 'symantec' in w.title.lower():
        print(f"  找到: {w.title}")
print("=" * 60)

# 連接到已開啟的賽門鐵克視窗
print("\n正在連接賽門鐵克視窗...")

try:
    # 用 uia backend（支援更多現代 UI 框架）
    app = Application(backend='uia').connect(title='狀態 - Symantec Endpoint Protection', timeout=10)

    # 取得主視窗
    main_window = app.window(title='狀態 - Symantec Endpoint Protection')

    print(f"找到視窗: {main_window.window_text()}")
    print("\n" + "=" * 80)
    print("UI 控制項列表:")
    print("=" * 80 + "\n")

    # 列出所有控制項
    main_window.print_control_identifiers()

except Exception as e:
    print(f"錯誤: {e}")
    print("\n請確認賽門鐵克視窗已開啟")
