#!/usr/bin/env python3
"""
弹窗检测与关闭工具：检测当前页面是否有弹窗并尝试关闭。
用法：python3 dismiss_popups.py [最大尝试次数]
返回：0=无弹窗或已关闭，1=仍有弹窗未能关闭
"""
import subprocess
import sys
import time
import xml.etree.ElementTree as ET

POPUP_KEYWORDS = [
    "同意", "允许", "拒绝", "关闭", "取消", "跳过", "知道了",
    "确定", "不再", "稍后", "立即登录", "暂不", "以后再说",
    "不了", "我知道了", "好的", "下次再说", "仅在使用中允许",
    "本次使用允许", "始终允许", "去设置"
]

DISMISS_KEYWORDS = [
    "关闭", "取消", "跳过", "暂不", "不了", "以后再说",
    "下次再说", "拒绝", "不再", "稍后", "我知道了", "知道了", "好的"
]

ALLOW_KEYWORDS = [
    "同意", "允许", "仅在使用中允许", "本次使用允许", "始终允许", "确定"
]

def run_adb(cmd):
    result = subprocess.run(f"adb {cmd}", shell=True, capture_output=True, text=True, timeout=15)
    return result.stdout.strip()

def dump_ui():
    """获取 UI 结构，返回 XML 字符串"""
    run_adb("shell uiautomator dump /sdcard/popup_check.xml")
    run_adb("pull /sdcard/popup_check.xml /tmp/popup_check.xml")
    try:
        with open("/tmp/popup_check.xml", "r") as f:
            return f.read()
    except:
        return ""

def find_popup_buttons(xml_str):
    """从 UI XML 中找到弹窗按钮及其坐标"""
    buttons = []
    try:
        root = ET.fromstring(xml_str)
    except:
        return buttons

    for node in root.iter("node"):
        text = node.get("text", "")
        desc = node.get("content-desc", "")
        clickable = node.get("clickable", "false")
        bounds = node.get("bounds", "")

        label = text or desc
        if not label or not bounds:
            continue

        # 解析坐标
        try:
            parts = bounds.replace("][", ",").replace("[", "").replace("]", "").split(",")
            x1, y1, x2, y2 = int(parts[0]), int(parts[1]), int(parts[2]), int(parts[3])
            # 过滤全屏元素（不是按钮）
            if x2 - x1 > 1000 and y2 - y1 > 2000:
                continue
        except:
            continue

        cx = (x1 + x2) // 2
        cy = (y1 + y2) // 2

        for kw in DISMISS_KEYWORDS:
            if kw in label:
                buttons.append(("dismiss", label, cx, cy))
                break
        else:
            for kw in ALLOW_KEYWORDS:
                if kw in label:
                    buttons.append(("allow", label, cx, cy))
                    break

    return buttons

def has_overlay(xml_str):
    """检测是否有大面积覆盖层（图片弹窗特征）"""
    try:
        root = ET.fromstring(xml_str)
    except:
        return False

    for node in root.iter("node"):
        bounds = node.get("bounds", "")
        clickable = node.get("clickable", "false")
        text = node.get("text", "")
        desc = node.get("content-desc", "")

        if not bounds:
            continue

        try:
            parts = bounds.replace("][", ",").replace("[", "").replace("]", "").split(",")
            x1, y1, x2, y2 = int(parts[0]), int(parts[1]), int(parts[2]), int(parts[3])
            w = x2 - x1
            h = y2 - y1
        except:
            continue

        # 大面积可点击元素，但不是根节点，可能是弹窗
        if clickable == "true" and w > 800 and h > 400 and h < 1500:
            if not text and not desc:
                # 额外检查：排除底部上拉面板（y 起点在屏幕下半部分的不算弹窗）
                if y1 < 500:
                    # 弹窗通常从屏幕上半部分开始覆盖
                    print(f"  检测到可能的图片弹窗: bounds=[{x1},{y1}][{x2},{y2}] ({w}x{h})")
                    return True

    return False

def main():
    max_attempts = int(sys.argv[1]) if len(sys.argv) > 1 else 3

    for attempt in range(max_attempts):
        print(f"\n--- 第 {attempt + 1} 次检测 ---")
        xml_str = dump_ui()

        if not xml_str:
            print("  UI dump 失败（可能是地图类 App），跳过弹窗检测")
            sys.exit(0)

        buttons = find_popup_buttons(xml_str)
        overlay = has_overlay(xml_str)

        if not buttons and not overlay:
            print("  ✅ 未检测到弹窗")
            sys.exit(0)

        if buttons:
            # 优先点击关闭/取消类按钮
            dismiss_btns = [b for b in buttons if b[0] == "dismiss"]
            allow_btns = [b for b in buttons if b[0] == "allow"]

            if dismiss_btns:
                btn = dismiss_btns[0]
                print(f"  策略1: 点击关闭按钮 '{btn[1]}' at ({btn[2]}, {btn[3]})")
                run_adb(f"shell input tap {btn[2]} {btn[3]}")
            elif allow_btns:
                btn = allow_btns[0]
                print(f"  策略1: 点击允许按钮 '{btn[1]}' at ({btn[2]}, {btn[3]})")
                run_adb(f"shell input tap {btn[2]} {btn[3]}")
            else:
                # 有弹窗关键词但没找到可点击的关闭按钮，尝试其他策略
                print("  策略2: 点击空白区域关闭弹窗")
                run_adb("shell input tap 540 100")
                time.sleep(1)
                # 如果空白点击没用，尝试返回键
                print("  策略3: 按返回键关闭弹窗")
                run_adb("shell input keyevent 4")
        elif overlay:
            # 图片弹窗，依次尝试多种关闭方式
            print("  策略1: 点击屏幕顶部空白区域")
            run_adb("shell input tap 540 100")
            time.sleep(1)
            # 检查是否还在
            xml2 = dump_ui()
            if has_overlay(xml2):
                print("  策略2: 点击屏幕底部空白区域")
                run_adb("shell input tap 540 2300")
                time.sleep(1)
                xml3 = dump_ui()
                if has_overlay(xml3):
                    print("  策略3: 按返回键")
                    run_adb("shell input keyevent 4")

        time.sleep(2)

    # 最终检查
    xml_str = dump_ui()
    buttons = find_popup_buttons(xml_str)
    overlay = has_overlay(xml_str)

    if buttons or overlay:
        print("\n  ⚠️ 仍有弹窗未能关闭")
        sys.exit(1)
    else:
        print("\n  ✅ 所有弹窗已关闭")
        sys.exit(0)

if __name__ == "__main__":
    main()
