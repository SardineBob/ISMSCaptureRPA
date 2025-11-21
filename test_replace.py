#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
測試 ODT 取代功能的簡化版本
"""

from odf.opendocument import load
import json


def get_all_text_nodes(element):
    """取得所有文字節點"""
    text_nodes = []
    if hasattr(element, 'data'):
        text_nodes.append(element)
    if hasattr(element, 'childNodes'):
        for child in element.childNodes:
            text_nodes.extend(get_all_text_nodes(child))
    return text_nodes


def replace_in_paragraph(element, replacements):
    """在段落中取代文字"""
    text_nodes = get_all_text_nodes(element)
    if not text_nodes:
        return 0

    # 合併文字
    combined = ''.join([n.data for n in text_nodes if hasattr(n, 'data')])

    print(f"    段落內容: '{combined[:100]}'")  # 顯示前100個字元

    # 取代
    modified = combined
    count = 0
    for old, new in replacements.items():
        if old in modified:
            print(f"      → 找到 '{old}'，取代為 '{new}'")
            modified = modified.replace(old, new)
            count += 1

    # 更新節點
    if modified != combined and text_nodes:
        text_nodes[0].data = modified
        for node in text_nodes[1:]:
            if hasattr(node, 'data'):
                node.data = ''

    return count


def process_element(element, replacements, depth=0):
    """遞迴處理元素"""
    # 取得元素的標籤名稱
    if hasattr(element, 'qname'):
        # qname 是一個 tuple，格式為 (namespace, localname)
        element_type = element.qname[1] if isinstance(element.qname, tuple) else str(element.qname)
    else:
        element_type = type(element).__name__

    indent = "  " * depth

    # 顯示元素類型
    print(f"{indent}[{element_type}]")

    count = 0

    if element_type in ['p', 'h']:  # p=段落, h=標題 (注意小寫)
        count = replace_in_paragraph(element, replacements)
    else:
        if hasattr(element, 'childNodes'):
            for child in element.childNodes:
                count += process_element(child, replacements, depth + 1)

    return count


def main():
    input_file = "test.odt"
    output_file = "test_modified.odt"

    # 讀取 JSON
    with open("data.json", 'r', encoding='utf-8') as f:
        replacements = json.load(f)

    print("要取代的內容:")
    for k, v in replacements.items():
        print(f"  '{k}' → '{v}'")

    print("\n開始處理...")

    # 載入文件
    doc = load(input_file)

    # 處理
    total = 0
    for element in doc.text.childNodes:
        total += process_element(element, replacements)

    print(f"\n總共取代了 {total} 個欄位")

    # 儲存
    doc.save(output_file)
    print(f"已儲存到 {output_file}")


if __name__ == "__main__":
    main()
