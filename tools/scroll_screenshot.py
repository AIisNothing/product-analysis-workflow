#!/usr/bin/env python3
"""
滚动截图工具：对当前 App 页面进行多次截图并拼接成完整长图。
用法：python3 scroll_screenshot.py <输出文件路径> [最大滚动次数]
"""
import subprocess
import sys
import os
import time

def run_adb(cmd):
    result = subprocess.run(f"adb {cmd}", shell=True, capture_output=True, text=True, timeout=15)
    return result.stdout.strip()

def screenshot(remote_path):
    run_adb(f"shell screencap -p {remote_path}")

def pull(remote_path, local_path):
    run_adb(f"pull {remote_path} {local_path}")

def swipe_up():
    """上滑一屏（从屏幕 70% 位置滑到 30% 位置）"""
    run_adb("shell input swipe 540 1680 540 720 300")

def get_screen_content_hash(img):
    """获取截图底部区域的像素哈希，用于判断是否滚动到底"""
    from PIL import Image
    # 取底部 200px 区域的像素采样
    w, h = img.size
    bottom = img.crop((0, h - 200, w, h))
    return hash(bottom.tobytes())

def main():
    from PIL import Image

    if len(sys.argv) < 2:
        print("用法: python3 scroll_screenshot.py <输出文件路径> [最大滚动次数]")
        sys.exit(1)

    output_path = sys.argv[1]
    max_scrolls = int(sys.argv[2]) if len(sys.argv) > 2 else 5

    os.makedirs(os.path.dirname(output_path) or '.', exist_ok=True)

    screenshots = []
    prev_hash = None

    for i in range(max_scrolls + 1):
        remote = f"/sdcard/scroll_{i}.png"
        local = f"/tmp/scroll_{i}.png"

        screenshot(remote)
        pull(remote, local)

        img = Image.open(local)
        current_hash = get_screen_content_hash(img)

        if prev_hash == current_hash:
            print(f"第 {i} 屏与上一屏相同，已到底部")
            break

        screenshots.append(img)
        prev_hash = current_hash
        print(f"第 {i} 屏截图完成 ({img.size})")

        if i < max_scrolls:
            swipe_up()
            time.sleep(1.5)

    if not screenshots:
        print("没有截到任何图")
        sys.exit(1)

    # 拼接：第一张完整保留，后续每张去掉顶部重叠区域（约 30%）
    w, h = screenshots[0].size
    overlap = int(h * 0.3)  # 假设 30% 重叠

    if len(screenshots) == 1:
        screenshots[0].save(output_path)
        print(f"只有一屏，直接保存: {output_path}")
    else:
        total_height = h + (h - overlap) * (len(screenshots) - 1)
        result = Image.new('RGB', (w, total_height))

        y = 0
        for idx, img in enumerate(screenshots):
            if idx == 0:
                result.paste(img, (0, 0))
                y = h
            else:
                # 去掉顶部重叠区域
                cropped = img.crop((0, overlap, w, h))
                result.paste(cropped, (0, y))
                y += h - overlap

        # 裁掉底部空白
        result = result.crop((0, 0, w, y))
        result.save(output_path, optimize=True)
        print(f"拼接完成: {len(screenshots)} 屏 -> {result.size}, 保存到 {output_path}")

    # 清理临时文件
    for i in range(len(screenshots)):
        try:
            os.remove(f"/tmp/scroll_{i}.png")
            run_adb(f"shell rm /sdcard/scroll_{i}.png")
        except:
            pass

if __name__ == "__main__":
    main()
