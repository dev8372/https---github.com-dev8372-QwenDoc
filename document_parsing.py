#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Document Parsing with Qwen3-VL

This script demonstrates how to use the Qwen3-VL model for document parsing.
It supports output in various formats including HTML, JSON, Markdown, and LaTeX.
"""

import os
import base64
import requests
from PIL import Image, ImageDraw, ImageFont
from io import BytesIO
from bs4 import BeautifulSoup, Tag
import re
from openai import OpenAI
from qwen_vl_utils import smart_resize
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

import dashscope


def inference_with_api(image_path, prompt, model_id="qwen-vl-max"):
    """
    使用dashscope库直接调用通义千问API进行推理
    
    Args:
        image_path (str): 图像文件路径
        prompt (str): 提示词
        model_id (str): 模型ID
        
    Returns:
        str: 模型输出结果
    """
    # 配置API密钥
    dashscope.api_key = os.getenv('DASHSCOPE_API_KEY')
    
    # 调用通义千问VL模型
    response = dashscope.MultiModalConversation.call(
        model=model_id,
        messages=[
            {
                "role": "user",
                "content": [
                    {
                        "image": image_path
                    },
                    {
                        "text": prompt
                    }
                ]
            }
        ]
    )
    
    # 处理响应
    if response.status_code == 200:
        return response.output.choices[0].message.content[0]['text']
    else:
        raise Exception(f"API调用失败: {response.status_code} - {response.message}")


def draw_bbox_html(image_path, full_predict):
    """
    可视化 Qwenvl HTML 的 data-bbox 框并展示文本，坐标为相对 0-1000。
    过滤规则：跳过 <ol>，仅绘制 <li> 子项和其它元素。
    
    Args:
        image_path (str): 图像文件路径或URL
        full_predict (str): 包含data-bbox属性的HTML内容
    """
    # 读取图片
    if image_path.startswith("http"):
        response = requests.get(image_path)
        image = Image.open(BytesIO(response.content)).convert("RGB")
    else:
        image = Image.open(image_path).convert("RGB")
    width = image.width
    height = image.height

    soup = BeautifulSoup(full_predict, 'html.parser')
    elements_with_bbox = soup.find_all(attrs={'data-bbox': True})

    # 保留原过滤逻辑
    filtered_elements = []
    for el in elements_with_bbox:
        if el.name == 'ol':
            continue  # 跳过 <ol>
        elif el.name == 'li' and el.parent.name == 'ol':
            filtered_elements.append(el)  # 仅保留 <ol> 下的 <li>
        else:
            filtered_elements.append(el)

    # 字体兼容
    try:
        # 尝试使用系统中已安装的中文字体
        font = ImageFont.truetype("simhei.ttf", 10)
    except Exception:
        try:
            font = ImageFont.truetype("NotoSansCJK-Regular.ttc", 10)
        except Exception:
            font = ImageFont.load_default()
    
    draw = ImageDraw.Draw(image)
    
    # 绘制框与文本
    for element in filtered_elements:
        bbox_str = element['data-bbox']
        text = element.get_text(strip=True)
        try:
            x1, y1, x2, y2 = map(int, bbox_str.split())
        except Exception:
            continue

        bx1 = int(x1 / 1000 * width)
        by1 = int(y1 / 1000 * height)
        bx2 = int(x2 / 1000 * width)
        by2 = int(y2 / 1000 * height)
        
        if bx1 > bx2:
            bx1, bx2 = bx2, bx1
        if by1 > by2:
            by1, by2 = by2, by1
            
        draw.rectangle([bx1, by1, bx2, by2], outline='red', width=2)
        draw.text((bx1, by2), text, fill='black', font=font)

    # 显示图像
    image.show()


def draw_bbox_markdown(image_path, md_content):
    """
    只可视化Markdown中的 <!-- Image/Table (x1, y1, x2, y2) --> 坐标框，坐标为相对0-1000
    Table 用绿色框，Image 用蓝色框。
    
    Args:
        image_path (str): 图像文件路径或URL
        md_content (str): 包含坐标信息的Markdown内容
    """
    if image_path.startswith("http"):
        response = requests.get(image_path)
        image = Image.open(BytesIO(response.content)).convert("RGB")
    else:
        image = Image.open(image_path).convert("RGB")
    width = image.width
    height = image.height

    pattern = r"<!-- (Image|Table) \(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*\) -->"
    matches = re.findall(pattern, md_content)
    draw = ImageDraw.Draw(image)
    
    for item in matches:
        typ, x1, y1, x2, y2 = item
        x1, y1, x2, y2 = map(int, [x1, y1, x2, y2])
        bx1 = int(x1 / 1000 * width)
        by1 = int(y1 / 1000 * height)
        bx2 = int(x2 / 1000 * width)
        by2 = int(y2 / 1000 * height)
        
        if bx1 > bx2:
            bx1, bx2 = bx2, bx1
        if by1 > by2:
            by1, by2 = by2, by1
            
        color = 'blue' if typ == "Image" else 'red'
        draw.rectangle([bx1, by1, bx2, by2], outline=color, width=6)

    # 显示图像
    image.show()


def clean_and_format_html(full_predict):
    """
    清理和格式化HTML内容
    
    Args:
        full_predict (str): 包含data-bbox等属性的HTML内容
        
    Returns:
        str: 清理后的HTML内容
    """
    soup = BeautifulSoup(full_predict, 'html.parser')
    
    # 正则表达式匹配'style'属性中的'color'样式
    color_pattern = re.compile(r'\bcolor:[^;]+;?')

    # 查找所有带有style属性的标签并移除'color'样式
    for tag in soup.find_all(style=True):
        original_style = tag.get('style', '')
        new_style = color_pattern.sub('', original_style)
        if not new_style.strip():
            del tag['style']
        else:
            new_style = new_style.rstrip(';')
            tag['style'] = new_style
            
    # 从所有标签中移除'data-bbox'和'data-polygon'属性
    for attr in ["data-bbox", "data-polygon"]:
        for tag in soup.find_all(attrs={attr: True}):
            del tag[attr]

    classes_to_update = ['formula.machine_printed', 'formula.handwritten']
    # 更新div标签中的特定类名
    for tag in soup.find_all(class_=True):
        if isinstance(tag, Tag) and 'class' in tag.attrs:
            new_classes = [cls if cls not in classes_to_update else 'formula' for cls in tag.get('class', [])]
            tag['class'] = list(dict.fromkeys(new_classes))  # 去重并更新类名

    # 清空具有特定类名的div内容并重新命名其类
    for div in soup.find_all('div', class_='image caption'):
        div.clear()
        div['class'] = ['image']

    classes_to_clean = ['music sheet', 'chemical formula', 'chart']
    # 清空具有特定类名的标签内容并移除'format'属性
    for class_name in classes_to_clean:
        for tag in soup.find_all(class_=class_name):
            if isinstance(tag, Tag):
                tag.clear()
                if 'format' in tag.attrs:
                    del tag['format']

    # 手动构建输出字符串
    output = []
    for child in soup.body.children:
        if isinstance(child, Tag):
            output.append(str(child))
            output.append('\n')  # 在每个顶级元素后添加换行符
        elif isinstance(child, str) and not child.strip():
            continue  # 忽略空白文本节点
    
    complete_html = f"""```html\n<html><body>\n{" ".join(output)}</body></html>\n```"""
    return complete_html


def main():
    """
    主函数，演示文档解析功能
    """
    # 示例图像URL
    img_url = "https://ofasys-multimodal-wlcb-3-toshanghai.oss-cn-shanghai.aliyuncs.com/Qwen3VL/demo/omni_parsing/179729.jpg"
    
    # 下载示例图像
    print("下载示例图像...")
    response = requests.get(img_url)
    img_name = os.path.basename(img_url)
    
    with open(img_name, "wb") as f:
        f.write(response.content)
    
    # 打开并显示原始图像
    image = Image.open(img_name)
    print(f"示例图像已保存为 {img_name}，尺寸：{image.size}")
    
    # 配置参数
    prompt = "qwenvl html"
    
    # 调用API进行推理
    print("调用Qwen3-VL模型进行文档解析...")
    output = inference_with_api(img_name, prompt)
    
    # 打印原始输出
    print("\n原始HTML输出：")
    print(output)
    
    # 可视化bounding boxes
    print("\n可视化bounding boxes...")
    draw_bbox_html(img_url, output)
    
    # 清理和格式化HTML
    print("\n清理和格式化HTML...")
    ordinary_html = clean_and_format_html(output)
    print(ordinary_html)
    
    print("\n文档解析完成！")


if __name__ == "__main__":
    main()
