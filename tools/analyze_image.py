#!/usr/bin/env python3
"""
图片分析工具：使用通义千问视觉模型分析本地截图。
用法：python3 analyze_image.py <图片路径> [分析提示词]
环境变量：DASHSCOPE_API_KEY
"""
import sys
import os
import base64
import json

def analyze_image(image_path, prompt="请详细描述这张App截图的界面布局、功能模块、按钮位置和文字内容。"):
    api_key = os.environ.get("DASHSCOPE_API_KEY")
    if not api_key:
        print("错误：请设置环境变量 DASHSCOPE_API_KEY")
        sys.exit(1)

    if not os.path.exists(image_path):
        print(f"错误：文件不存在 {image_path}")
        sys.exit(1)

    # 读取图片并转 base64
    with open(image_path, "rb") as f:
        image_data = base64.b64encode(f.read()).decode()

    # 获取图片格式
    ext = os.path.splitext(image_path)[1].lower()
    mime_type = {"png": "image/png", "jpg": "image/jpeg", "jpeg": "image/jpeg"}.get(ext.lstrip("."), "image/png")

    # 调用通义千问 VL API
    import urllib.request

    url = "https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions"

    payload = {
        "model": "qwen-vl-max",
        "messages": [
            {
                "role": "user",
                "content": [
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:{mime_type};base64,{image_data}"
                        }
                    },
                    {
                        "type": "text",
                        "text": prompt
                    }
                ]
            }
        ],
        "max_tokens": 2000
    }

    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {api_key}"
    }

    req = urllib.request.Request(url, data=json.dumps(payload).encode(), headers=headers)

    try:
        import ssl
        ctx = ssl.create_default_context()
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
        with urllib.request.urlopen(req, timeout=60, context=ctx) as resp:
            result = json.loads(resp.read().decode())
            content = result["choices"][0]["message"]["content"]
            return content
    except Exception as e:
        print(f"API 调用失败: {e}")
        sys.exit(1)


def main():
    if len(sys.argv) < 2:
        print("用法: python3 analyze_image.py <图片路径> [分析提示词]")
        print("环境变量: DASHSCOPE_API_KEY=你的API密钥")
        sys.exit(1)

    image_path = sys.argv[1]
    prompt = sys.argv[2] if len(sys.argv) > 2 else "请详细描述这张App截图的界面布局。从上到下列出每个模块的位置、功能、文字内容。如果有弹窗，请指出弹窗的位置和内容。"

    print(f"分析图片: {image_path}")
    print(f"提示词: {prompt}")
    print("---")

    result = analyze_image(image_path, prompt)
    print(result)


if __name__ == "__main__":
    main()
