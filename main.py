#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ODT 檔案處理程式
功能：讀取現有的 ODT 檔案，添加文字內容，另存為新的 ODT 檔案並匯出 PDF
"""

from odf import text, teletype
from odf.opendocument import load, OpenDocumentText
from odf.draw import Frame, Image
from odf.style import GraphicProperties
import subprocess
import sys
import os
import json
import base64
from PIL import Image as PILImage
from captureISMS_1 import capture_cmd_output
from captureISMS_2 import capture_screensaver_settings
from captureISMS_3 import capture_programs_features
from captureISMS_4 import capture_symantec
from captureISMS_5 import capture_windows_update_history
from captureISMS_6 import capture_7zip_about
from captureISMS_7 import capture_dsic_tray_icon
from captureISMS_8 import capture_dsic_log
from captureISMS_9 import capture_folders


def get_all_text_nodes(element):
    """
    遞迴取得元素中的所有文字節點

    Args:
        element: ODT 元素

    Returns:
        文字節點列表
    """
    text_nodes = []

    if hasattr(element, 'data'):
        text_nodes.append(element)

    if hasattr(element, 'childNodes'):
        for child in element.childNodes:
            text_nodes.extend(get_all_text_nodes(child))

    return text_nodes


def insert_images_to_paragraph(doc, paragraph, image_paths, max_width_cm=15):
    """
    將圖片插入到段落中，並等比例縮小

    Args:
        doc: ODT 文件物件
        paragraph: 段落元素
        image_paths: 圖片路徑列表
        max_width_cm: 最大寬度（公分），預設 15cm

    Returns:
        成功插入的圖片數量
    """
    inserted_count = 0

    # 清空段落內容（改用更安全的方式）
    try:
        # 收集所有子節點
        children_to_remove = list(paragraph.childNodes)
        # 逐一移除
        for child in children_to_remove:
            try:
                paragraph.removeChild(child)
            except:
                # 如果無法移除，嘗試直接清空
                pass

        # 如果還有殘留，直接清空列表
        if paragraph.childNodes:
            paragraph.childNodes = []
    except Exception as e:
        print(f"  ⚠ 清空段落時發生錯誤: {e}，使用替代方法")
        paragraph.childNodes = []

    # 插入每張圖片
    for img_path in image_paths:
        if not os.path.exists(img_path):
            print(f"  ⚠ 圖片不存在: {img_path}，使用 404.png 替代")
            img_path = r'./images/404.png'
            if not os.path.exists(img_path):
                print(f"  ✗ 404.png 也不存在，跳過")
                continue

        try:
            # 讀取圖片以取得原始尺寸
            img = PILImage.open(img_path)
            orig_width, orig_height = img.size
            img.close()

            # 計算等比例縮放後的尺寸
            # 假設 DPI = 96，1 inch = 2.54 cm
            # 圖片寬度(像素) / DPI * 2.54 = 圖片寬度(cm)
            dpi = 96
            orig_width_cm = (orig_width / dpi) * 2.54
            orig_height_cm = (orig_height / dpi) * 2.54

            # 如果原始寬度超過最大寬度，等比例縮小
            if orig_width_cm > max_width_cm:
                scale_ratio = max_width_cm / orig_width_cm
                final_width_cm = max_width_cm
                final_height_cm = orig_height_cm * scale_ratio
            else:
                # 保持原始尺寸
                final_width_cm = orig_width_cm
                final_height_cm = orig_height_cm

            # 將圖片加入文件
            href = doc.addPicture(img_path)

            # 創建圖片框架（設定計算後的寬度和高度）
            frame = Frame(
                width=f"{final_width_cm:.2f}cm",
                height=f"{final_height_cm:.2f}cm",
                anchortype="as-char"
            )

            # 創建圖片元素
            image = Image(href=href)
            frame.addElement(image)

            # 將框架加入段落
            paragraph.addElement(frame)

            # 如果有多張圖片，在圖片之間加入換行
            if inserted_count < len(image_paths) - 1:
                paragraph.addElement(text.LineBreak())

            print(f"  ✓ 圖片已插入: {img_path} (原始: {orig_width}x{orig_height}px, 插入: {final_width_cm:.2f}x{final_height_cm:.2f}cm)")
            inserted_count += 1

        except Exception as e:
            print(f"  ✗ 插入圖片失敗 {img_path}: {e}")
            import traceback
            traceback.print_exc()

    return inserted_count


def replace_text_in_nodes(text_nodes, replacements, groups=None):
    """
    在文字節點列表中進行智能取代

    Args:
        text_nodes: 文字節點列表
        replacements: 要取代的文字字典
        groups: 群組取代規則列表

    Returns:
        取代的次數
    """
    if not text_nodes:
        return 0

    replace_count = 0

    # 步驟 1: 處理群組取代（同層級分散的文字節點）
    if groups:
        for group in groups:
            pattern = group.get('pattern', [])
            replacement_text = group.get('replacement', '')

            if not pattern:
                continue

            # 嘗試在連續的節點中找到匹配的模式
            for i in range(len(text_nodes) - len(pattern) + 1):
                # 檢查從位置 i 開始的連續節點是否匹配模式
                match = True
                matched_nodes = []

                for j, pattern_text in enumerate(pattern):
                    node = text_nodes[i + j]
                    if not hasattr(node, 'data') or node.data != pattern_text:
                        match = False
                        break
                    matched_nodes.append(node)

                if match and matched_nodes:
                    # 找到匹配！將第一個節點設為取代文字，其餘清空
                    matched_nodes[0].data = replacement_text
                    for node in matched_nodes[1:]:
                        node.data = ''

                    pattern_str = ''.join(pattern)
                    print(f"  ✓ 已取代（群組）: '{pattern_str}' → '{replacement_text}'")
                    replace_count += 1
                    break  # 找到一個匹配後就跳過，避免重複取代

    # 步驟 2: 處理一般的單節點取代
    for node in text_nodes:
        if not hasattr(node, 'data'):
            continue

        original = node.data
        for old_text, new_text in replacements.items():
            if old_text in node.data:
                node.data = node.data.replace(old_text, new_text)
                if node.data != original:
                    print(f"  ✓ 已取代: '{old_text}' → '{new_text}'")
                    replace_count += 1
                    original = node.data

    # 步驟 3: 如果還是沒找到，嘗試在合併文字中尋找
    if replace_count == 0:
        combined_text = ''.join([n.data for n in text_nodes if hasattr(n, 'data')])

        for old_text, new_text in replacements.items():
            if old_text in combined_text:
                modified_text = combined_text.replace(old_text, new_text)

                if modified_text != combined_text:
                    text_nodes[0].data = modified_text
                    for node in text_nodes[1:]:
                        if hasattr(node, 'data'):
                            node.data = ''

                    print(f"  ✓ 已取代（合併）: '{old_text}' → '{new_text}'")
                    replace_count += 1
                    break

    return replace_count


def replace_checkbox_before_keyword(text_nodes, keyword="符合", old_checkbox_b64="74Kj", new_checkbox_b64="4pag"):
    """
    找出所有完全匹配關鍵字的文字節點，往前找最近的勾選框節點並替換
    使用節點階層處理，不使用字串合併

    Args:
        text_nodes: 文字節點列表
        keyword: 要搜尋的關鍵字（必須完全匹配）
        old_checkbox_b64: 要替換的舊勾選框（base64編碼）
        new_checkbox_b64: 新的勾選框（base64編碼）

    Returns:
        替換的次數
    """
    import base64

    # 將 base64 解碼成實際符號
    old_checkbox = base64.b64decode(old_checkbox_b64).decode('utf-8')
    new_checkbox = base64.b64decode(new_checkbox_b64).decode('utf-8')

    replace_count = 0

    # 遍歷所有文字節點，找出完全匹配關鍵字的節點
    for i, node in enumerate(text_nodes):
        if not hasattr(node, 'data') or not node.data:
            continue

        # 確保 node.data 是字串
        if not isinstance(node.data, str):
            continue

        # 檢查節點內容是否完全匹配關鍵字
        node_text = node.data.strip()
        if node_text == keyword:
            # 找到「符合」節點！現在往前找最近的包含 old_checkbox 的節點
            # 先檢查前一個節點是否為「不」
            if i > 0:
                prev_node = text_nodes[i - 1]
                if hasattr(prev_node, 'data') and isinstance(prev_node.data, str) and prev_node.data.strip() == '不':
                    # 這是「不符合」，跳過
                    continue

            # 往前搜尋包含 old_checkbox 的節點
            for j in range(i - 1, -1, -1):
                prev_node = text_nodes[j]
                if hasattr(prev_node, 'data') and isinstance(prev_node.data, str) and old_checkbox in prev_node.data:
                    # 找到包含 □ 的節點！
                    prev_node.data = prev_node.data.replace(old_checkbox, new_checkbox, 1)
                    print(f"  ✓ 勾選框替換: 「{old_checkbox}」→「{new_checkbox}」(在節點「{keyword}」前)")
                    replace_count += 1
                    break

    return replace_count


def replace_text_in_paragraph(element, replacements, groups=None, enable_checkbox_replacement=False):
    """
    在段落層級進行文字取代（處理分散的文字節點）

    Args:
        element: ODT 段落元素
        replacements: 要取代的文字字典 {舊文字: 新文字}
        groups: 群組取代規則列表
        enable_checkbox_replacement: 是否啟用勾選框自動替換功能

    Returns:
        取代的次數
    """
    # 取得所有文字節點
    text_nodes = get_all_text_nodes(element)

    replace_count = replace_text_in_nodes(text_nodes, replacements, groups)

    # 如果啟用勾選框替換功能
    if enable_checkbox_replacement:
        replace_count += replace_checkbox_before_keyword(text_nodes)

    return replace_count




def replace_text_in_element(doc, element, replacements, groups=None, enable_checkbox_replacement=False, image_counter=None):
    """
    遞迴搜尋並取代元素中的文字，支援圖片插入

    Args:
        doc: ODT 文件物件
        element: ODT 元素
        replacements: 要取代的文字字典 {舊文字: 新文字}
        groups: 群組取代規則列表
        enable_checkbox_replacement: 是否啟用勾選框自動替換功能
        image_counter: 圖片計數器字典 {pattern: count}

    Returns:
        取代的次數
    """
    if image_counter is None:
        image_counter = {}

    replace_count = 0

    # 取得元素的標籤名稱
    if hasattr(element, 'qname'):
        # qname 是一個 tuple，格式為 (namespace, localname)
        element_type = element.qname[1] if isinstance(element.qname, tuple) else str(element.qname)
    else:
        element_type = type(element).__name__

    # 對於段落和標題元素，檢查是否需要插入圖片
    if element_type in ['p', 'h']:  # p=段落, h=標題 (注意小寫)
        # 先檢查是否有圖片需要插入
        if groups:
            text_nodes = get_all_text_nodes(element)
            combined_text = ''.join([n.data for n in text_nodes if hasattr(n, 'data')])

            # 建立 pattern 到所有匹配 groups 的映射
            # 格式: {pattern_str: [group1, group2, group3, ...]}
            pattern_groups_map = {}
            for group in groups:
                pattern = group.get('pattern', [])
                replacement = group.get('replacement', '')
                pattern_str = ''.join(pattern) if isinstance(pattern, list) else pattern

                # 只處理圖片類型的 replacement（陣列）
                if isinstance(replacement, list):
                    if pattern_str not in pattern_groups_map:
                        pattern_groups_map[pattern_str] = []
                    pattern_groups_map[pattern_str].append(group)

            # 檢查當前段落是否包含任何圖片 pattern
            for pattern_str, group_list in pattern_groups_map.items():
                if pattern_str in combined_text:
                    # 取得當前 pattern 的出現次數
                    if pattern_str not in image_counter:
                        image_counter[pattern_str] = 0

                    current_count = image_counter[pattern_str]

                    # 檢查是否有對應的 group（第 1 次出現 → group_list[0]，第 2 次 → group_list[1]）
                    if current_count < len(group_list):
                        target_group = group_list[current_count]
                        image_paths = target_group.get('replacement', [])

                        if image_paths:
                            inserted = insert_images_to_paragraph(doc, element, image_paths)
                            if inserted > 0:
                                print(f"  ✓ 第 {current_count + 1} 次「{pattern_str}」圖片已插入 ({inserted} 張)")
                                replace_count += inserted
                                image_counter[pattern_str] += 1
                                return replace_count  # 已處理圖片，不需要繼續文字替換

                    image_counter[pattern_str] += 1

        # 一般文字替換
        replace_count += replace_text_in_paragraph(element, replacements, groups, enable_checkbox_replacement)
    else:
        # 對於其他元素（如表格、列表等），遞迴處理子元素
        if hasattr(element, 'childNodes'):
            for child in element.childNodes:
                replace_count += replace_text_in_element(doc, child, replacements, groups, enable_checkbox_replacement, image_counter)

    return replace_count


def modify_odt_file(input_file, output_file, replacements=None, groups=None, enable_checkbox_replacement=True):
    """
    修改 ODT 檔案，根據字典取代文字內容

    Args:
        input_file: 輸入的 ODT 檔案路徑
        output_file: 輸出的 ODT 檔案路徑
        replacements: 要取代的文字字典 {舊文字: 新文字}，若為 None 則不取代
        groups: 群組取代規則列表
        enable_checkbox_replacement: 是否啟用勾選框自動替換功能（預設啟用）
    """
    try:
        # 在處理圖片之前，先執行螢幕截圖
        if groups:
            # 檢查是否有圖片需要插入
            has_images = any(isinstance(group.get('replacement', ''), list) for group in groups)
            if has_images:
                print("\n" + "=" * 60)
                print("偵測到需要插入圖片，正在執行螢幕截圖程式...")
                print("=" * 60)

                # 步驟 1: 截圖 CMD 視窗
                try:
                    print("\n[步驟 1] 執行 CMD 視窗截圖...")
                    screenshot_file = capture_cmd_output()
                    if screenshot_file:
                        print(f"✓ CMD 視窗截圖成功，圖片已儲存: {screenshot_file}")
                    else:
                        print("⚠ CMD 視窗截圖完成，但未返回檔案路徑")
                        print("⚠ 將繼續處理文件，但可能缺少截圖")
                except Exception as e:
                    print(f"✗ 執行 CMD 視窗截圖時發生錯誤: {e}")
                    print("⚠ 將繼續處理文件，但可能缺少截圖")
                    import traceback
                    traceback.print_exc()

                # 步驟 2: 截圖螢幕保護裝置設定視窗
                try:
                    print("\n[步驟 2] 執行螢幕保護裝置設定視窗截圖...")
                    screenshot_file = capture_screensaver_settings()
                    if screenshot_file:
                        print(f"✓ 螢幕保護裝置設定視窗截圖成功，圖片已儲存: {screenshot_file}")
                    else:
                        print("⚠ 螢幕保護裝置設定視窗截圖失敗或未返回檔案路徑")
                        print("⚠ 將繼續處理文件，但可能缺少截圖")
                except Exception as e:
                    print(f"✗ 執行螢幕保護裝置設定視窗截圖時發生錯誤: {e}")
                    print("⚠ 將繼續處理文件，但可能缺少截圖")
                    import traceback
                    traceback.print_exc()

                # 步驟 3: 截圖程式與功能視窗
                try:
                    print("\n[步驟 3] 執行程式與功能視窗截圖...")
                    screenshot_file = capture_programs_features()
                    if screenshot_file:
                        print(f"✓ 程式與功能視窗截圖成功，圖片已儲存: {screenshot_file}")
                    else:
                        print("⚠ 程式與功能視窗截圖失敗或未返回檔案路徑")
                        print("⚠ 將繼續處理文件，但可能缺少截圖")
                except Exception as e:
                    print(f"✗ 執行程式與功能視窗截圖時發生錯誤: {e}")
                    print("⚠ 將繼續處理文件，但可能缺少截圖")
                    import traceback
                    traceback.print_exc()

                # 步驟 4: 截圖賽門鐵克視窗
                try:
                    print("\n[步驟 4] 執行賽門鐵克視窗截圖...")
                    screenshot_file = capture_symantec()
                    if screenshot_file:
                        print(f"✓ 賽門鐵克視窗截圖成功，圖片已儲存: {screenshot_file}")
                    else:
                        print("⚠ 賽門鐵克視窗截圖失敗或未返回檔案路徑")
                        print("⚠ 將繼續處理文件，但可能缺少截圖")
                except Exception as e:
                    print(f"✗ 執行賽門鐵克視窗截圖時發生錯誤: {e}")
                    print("⚠ 將繼續處理文件，但可能缺少截圖")
                    import traceback
                    traceback.print_exc()

                # 步驟 5: 截圖 Windows Update 更新紀錄
                try:
                    print("\n[步驟 5] 執行 Windows Update 更新紀錄截圖...")
                    screenshot_file = capture_windows_update_history()
                    if screenshot_file:
                        print(f"✓ Windows Update 更新紀錄截圖成功，圖片已儲存: {screenshot_file}")
                    else:
                        print("⚠ Windows Update 更新紀錄截圖失敗或未返回檔案路徑")
                        print("⚠ 將繼續處理文件，但可能缺少截圖")
                except Exception as e:
                    print(f"✗ 執行 Windows Update 更新紀錄截圖時發生錯誤: {e}")
                    print("⚠ 將繼續處理文件，但可能缺少截圖")
                    import traceback
                    traceback.print_exc()

                # 步驟 6: 截圖 7-Zip 關於視窗
                try:
                    print("\n[步驟 6] 執行 7-Zip 關於視窗截圖...")
                    screenshot_file = capture_7zip_about()
                    if screenshot_file:
                        print(f"✓ 7-Zip 關於視窗截圖成功，圖片已儲存: {screenshot_file}")
                    else:
                        print("⚠ 7-Zip 未安裝或截圖失敗，略過此步驟")
                except Exception as e:
                    print(f"✗ 執行 7-Zip 關於視窗截圖時發生錯誤: {e}")
                    print("⚠ 將繼續處理文件，但可能缺少截圖")
                    import traceback
                    traceback.print_exc()

                # 步驟 7: 截圖 DSIC 外接儲存媒體監控系統
                try:
                    print("\n[步驟 7] 執行 DSIC 外接儲存媒體監控系統截圖...")
                    screenshot_file = capture_dsic_tray_icon()
                    if screenshot_file:
                        print(f"✓ DSIC 截圖成功，圖片已儲存: {screenshot_file}")
                    else:
                        print("⚠ DSIC 截圖失敗或找不到 icon，略過此步驟")
                except Exception as e:
                    print(f"✗ 執行 DSIC 截圖時發生錯誤: {e}")
                    print("⚠ 將繼續處理文件，但可能缺少截圖")
                    import traceback
                    traceback.print_exc()

                # 步驟 8: 截圖 DSIC 監控日誌
                try:
                    print("\n[步驟 8] 執行 DSIC 監控日誌截圖...")
                    screenshot_file = capture_dsic_log()
                    if screenshot_file:
                        print(f"✓ DSIC 日誌截圖成功，圖片已儲存: {screenshot_file}")
                    else:
                        print("⚠ DSIC 日誌截圖失敗或找不到檔案，略過此步驟")
                except Exception as e:
                    print(f"✗ 執行 DSIC 日誌截圖時發生錯誤: {e}")
                    print("⚠ 將繼續處理文件，但可能缺少截圖")
                    import traceback
                    traceback.print_exc()

                # 步驟 9: 截圖資料夾（下載、資源回收桶、C:\temp）
                try:
                    print("\n[步驟 9] 執行資料夾截圖（下載、資源回收桶、C:\\temp）...")
                    screenshot_files = capture_folders()
                    if screenshot_files:
                        print(f"✓ 資料夾截圖成功，共 {len(screenshot_files)} 張")
                    else:
                        print("⚠ 資料夾截圖失敗，略過此步驟")
                except Exception as e:
                    print(f"✗ 執行資料夾截圖時發生錯誤: {e}")
                    print("⚠ 將繼續處理文件，但可能缺少截圖")
                    import traceback
                    traceback.print_exc()

                print("=" * 60)
                print()

        # 載入現有的 ODT 檔案
        print(f"正在讀取檔案: {input_file}")
        doc = load(input_file)

        # 如果有提供取代字典，進行文字取代
        if replacements or groups:
            print(f"\n開始處理文件內容...")
            if replacements:
                print(f"一般取代: {list(replacements.keys())}")
            if groups:
                print(f"群組取代: {len(groups)} 個群組")
            if enable_checkbox_replacement:
                print(f"勾選框自動替換: 啟用（將「符合」前的 □ 替換為 ■，不包含「不符合」）")

            total_replaced = 0

            # 記錄哪些欄位已被取代
            replaced_fields = set()

            # 搜尋並取代文件主體中的所有文字
            print("\n[1] 處理文件主體內容...")
            image_counter = {}  # 初始化圖片計數器
            for element in doc.text.childNodes:
                total_replaced += replace_text_in_element(doc, element, replacements or {}, groups, enable_checkbox_replacement, image_counter)

            # 搜尋並取代自動文字區域（automatic-styles, styles等）
            print("\n[2] 處理樣式和其他區域...")
            if hasattr(doc, 'automaticstyles'):
                for element in doc.automaticstyles.childNodes:
                    total_replaced += replace_text_in_element(doc, element, replacements or {}, groups, enable_checkbox_replacement, image_counter)

            if hasattr(doc, 'styles'):
                for element in doc.styles.childNodes:
                    total_replaced += replace_text_in_element(doc, element, replacements or {}, groups, enable_checkbox_replacement, image_counter)

            # 使用 teletype 模組進行全面搜尋與取代
            print("\n[3] 使用 teletype 進行深度搜尋...")
            if replacements:
                for old_text, new_text in replacements.items():
                    # 取得所有文字元素
                    all_text = teletype.extractText(doc.text)
                    if old_text in all_text:
                        replaced_fields.add(old_text)
                        print(f"  ℹ 在文件中找到 '{old_text}'")

            print(f"\n總共處理了 {total_replaced} 次取代")

            # 檢查未被取代的欄位
            if replacements:
                not_found = set(replacements.keys()) - replaced_fields
                if not_found:
                    print(f"\n⚠ 警告：以下欄位未在文件中找到:")
                    for field in not_found:
                        print(f"  - '{field}'")

        # 儲存為新的 ODT 檔案
        print(f"\n正在儲存新檔案: {output_file}")
        doc.save(output_file)
        print(f"✓ ODT 檔案已成功儲存: {output_file}")

        return True

    except Exception as e:
        print(f"✗ 修改 ODT 檔案時發生錯誤: {e}")
        import traceback
        traceback.print_exc()
        return False


def load_json_data(json_file):
    """
    讀取 JSON 檔案

    Args:
        json_file: JSON 檔案路徑

    Returns:
        (replacements, groups, config) 元組，若失敗則返回 (None, None, None)
        config 包含: input_file, output_odt, output_pdf, libreoffice_portable_path
    """
    try:
        print(f"正在讀取 JSON 檔案: {json_file}")
        with open(json_file, 'r', encoding='utf-8') as f:
            data = json.load(f)

        # 支援多種格式
        if 'replacements' in data or 'groups' in data:
            # 新格式
            replacements = data.get('replacements', {})
            groups = data.get('groups', [])

            # 讀取檔案配置
            config = {
                'input_file': data.get('input_file', 'test.odt'),
                'output_odt': data.get('output_odt', 'test_modified.odt'),
                'output_pdf': data.get('output_pdf', 'test_modified.pdf'),
                'libreoffice_portable_path': data.get('libreoffice_portable_path', r".\LibreOfficePortable_25.2.3")
            }

            print(f"✓ 成功讀取配置:")
            print(f"  - 輸入檔案: {config['input_file']}")
            print(f"  - 輸出 ODT: {config['output_odt']}")
            print(f"  - 輸出 PDF: {config['output_pdf']}")
            if replacements:
                print(f"  - 一般取代: {len(replacements)} 個欄位")
                for key, value in replacements.items():
                    print(f"    • {key}: {value}")
            if groups:
                print(f"  - 群組取代: {len(groups)} 個群組")
                for group in groups:
                    pattern = ''.join(group.get('pattern', []))
                    replacement = group.get('replacement', '')
                    if isinstance(replacement, list):
                        print(f"    • {pattern}: [圖片 x{len(replacement)}]")
                    else:
                        print(f"    • {pattern}: {replacement}")

            return replacements, groups, config
        else:
            # 舊格式 - 向後兼容
            print(f"✓ 成功讀取 {len(data)} 個欄位 (舊格式)")
            for key, value in data.items():
                print(f"  - {key}: {value}")
            config = {
                'input_file': 'test.odt',
                'output_odt': 'test_modified.odt',
                'output_pdf': 'test_modified.pdf',
                'libreoffice_portable_path': r".\LibreOfficePortable_25.2.3"
            }
            return data, None, config

    except Exception as e:
        print(f"✗ 讀取 JSON 檔案失敗: {e}")
        return None, None, None


def export_to_pdf_libreoffice(odt_file, pdf_file, libreoffice_portable_path=None):
    """
    使用 LibreOffice 將 ODT 檔案匯出為 PDF

    Args:
        odt_file: ODT 檔案路徑
        pdf_file: PDF 檔案路徑
        libreoffice_portable_path: LibreOffice Portable 的自訂路徑（可選，當找不到已安裝版本時使用）
    """
    try:
        # 取得檔案的目錄和檔名
        output_dir = os.path.dirname(os.path.abspath(pdf_file))

        print(f"正在將 ODT 轉換為 PDF...")
        print(f"正在搜尋 LibreOffice...")

        soffice_path = None

        # 步驟 1: 先嘗試找已安裝的 LibreOffice
        installed_paths = [
            r"C:\Program Files\LibreOffice\program\soffice.exe",
            r"C:\Program Files (x86)\LibreOffice\program\soffice.exe",
        ]

        print("  [1] 搜尋已安裝的 LibreOffice...")
        for path in installed_paths:
            if os.path.exists(path):
                soffice_path = path
                print(f"  ✓ 找到已安裝的 LibreOffice: {path}")
                break

        # 步驟 2: 如果沒找到已安裝版本，嘗試使用自訂路徑或常見 Portable 路徑
        if not soffice_path:
            print("  ✗ 未找到已安裝的 LibreOffice")
            print("  [2] 搜尋 Portable 版本...")

            portable_paths = []

            # 如果有指定自訂路徑，優先使用
            if libreoffice_portable_path:
                # 支援相對路徑，轉換為絕對路徑
                abs_portable_path = os.path.abspath(libreoffice_portable_path)
                custom_path = os.path.join(abs_portable_path, "App", "libreoffice", "program", "soffice.exe")
                portable_paths.append(custom_path)
                print(f"  → 檢查自訂路徑: {custom_path}")

            # 常見的 Portable 版路徑
            portable_paths.extend([
                r"C:\LibreOfficePortable\App\libreoffice\program\soffice.exe",
                r"D:\LibreOfficePortable\App\libreoffice\program\soffice.exe",
                r"E:\LibreOfficePortable\App\libreoffice\program\soffice.exe",
            ])

            for path in portable_paths:
                if os.path.exists(path):
                    soffice_path = path
                    print(f"  ✓ 找到 Portable 版 LibreOffice: {path}")
                    break

        # 如果還是沒找到，顯示錯誤訊息
        if not soffice_path:
            print("\n✗ 找不到 LibreOffice")
            print("請確認：")
            print("  1. 已安裝 LibreOffice (https://www.libreoffice.org/download/)")
            print("  或")
            print("  2. 在程式中設定 LibreOffice Portable 的路徑")
            print("     例如: libreoffice_portable_path = r'C:\\PortableApps\\LibreOfficePortable'")
            return False

        # 執行轉換命令
        cmd = [
            soffice_path,
            "--headless",
            "--convert-to", "pdf",
            "--outdir", output_dir,
            os.path.abspath(odt_file)
        ]

        result = subprocess.run(cmd, capture_output=True, text=True)

        if result.returncode == 0:
            print(f"✓ PDF 檔案已成功匯出: {pdf_file}")
            return True
        else:
            print(f"✗ 轉換失敗: {result.stderr}")
            return False

    except Exception as e:
        print(f"✗ 匯出 PDF 時發生錯誤: {e}")
        return False


def main():
    # ==================== 設定區 ====================
    json_file = "data.json"  # JSON 資料檔案（所有設定都從這裡讀取）
    # ===============================================

    print("=" * 60)
    print("ODT 檔案處理程式 - 自動填寫欄位")
    print("=" * 60)

    # 1. 讀取 JSON 資料
    replacements, groups, config = load_json_data(json_file)
    if config is None:
        print("✗ 無法讀取 JSON 資料，程式終止")
        sys.exit(1)

    # 從 config 取得檔案路徑
    input_file = config['input_file']
    output_odt = config['output_odt']
    output_pdf = config['output_pdf']
    libreoffice_portable_path = config['libreoffice_portable_path']

    # 檢查輸入檔案是否存在
    if not os.path.exists(input_file):
        print(f"✗ 找不到輸入檔案: {input_file}")
        sys.exit(1)

    print()

    # 2. 修改 ODT 檔案（取代欄位）
    if modify_odt_file(input_file, output_odt, replacements, groups):
        print()

        # 3. 匯出為 PDF
        export_to_pdf_libreoffice(output_odt, output_pdf, libreoffice_portable_path)

    print("=" * 60)
    print("處理完成")
    print("=" * 60)


if __name__ == "__main__":
    main()
