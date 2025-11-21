#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ODT 除錯工具 - 顯示 ODT 檔案中的所有文字內容
"""

from odf import text, teletype
from odf.opendocument import load
import sys


def show_element_structure(element, indent=0, max_depth=10):
    """
    顯示元素結構和文字內容

    Args:
        element: ODT 元素
        indent: 縮排層級
        max_depth: 最大遞迴深度
    """
    if indent > max_depth:
        return

    prefix = "  " * indent

    # 顯示元素類型
    element_type = type(element).__name__

    # 如果有文字資料，顯示出來
    if hasattr(element, 'data') and element.data.strip():
        # 移除換行字元以便更好地閱讀
        display_data = element.data.replace('\n', '\\n').replace('\t', '\\t')
        print(f"{prefix}[{element_type}] 文字內容: \"{display_data}\"")

    # 遞迴處理子元素
    if hasattr(element, 'childNodes'):
        for child in element.childNodes:
            show_element_structure(child, indent + 1, max_depth)


def analyze_odt(file_path):
    """
    分析 ODT 檔案並顯示所有文字內容

    Args:
        file_path: ODT 檔案路徑
    """
    try:
        print("=" * 60)
        print(f"分析 ODT 檔案: {file_path}")
        print("=" * 60)

        # 載入 ODT 檔案
        doc = load(file_path)

        # 使用 teletype 提取所有文字
        print("\n[方法 1] 使用 teletype 提取的完整文字:")
        print("-" * 60)
        all_text = teletype.extractText(doc.text)
        print(all_text)

        # 顯示文件結構
        print("\n" + "=" * 60)
        print("[方法 2] 文件結構分析 (顯示每個文字節點):")
        print("=" * 60)
        for element in doc.text.childNodes:
            show_element_structure(element)

        print("\n" + "=" * 60)
        print("分析完成")
        print("=" * 60)

        # 搜尋特定關鍵字
        keywords = ["請填入", "姓名", "部門", "分機", "財產"]
        print("\n關鍵字搜尋結果:")
        print("-" * 60)
        for keyword in keywords:
            if keyword in all_text:
                # 找出包含關鍵字的片段
                lines = all_text.split('\n')
                matching_lines = [line for line in lines if keyword in line]
                if matching_lines:
                    print(f"\n包含 '{keyword}' 的行:")
                    for line in matching_lines[:5]:  # 只顯示前5個
                        print(f"  → {line.strip()}")

    except Exception as e:
        print(f"✗ 分析失敗: {e}")
        import traceback
        traceback.print_exc()


def main():
    if len(sys.argv) > 1:
        file_path = sys.argv[1]
    else:
        file_path = "test.odt"

    analyze_odt(file_path)


if __name__ == "__main__":
    main()
