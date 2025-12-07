#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
文档解析主程序

这个程序整合了通义千问视觉大模型的文档解析功能，支持HTML和Markdown两种格式的输出。
"""

import os
import requests
import time
from PIL import Image
from io import BytesIO
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 导入自定义模块
try:
    from api_inference import inference_with_api
    from visualization_utils import draw_bbox_html, draw_bbox_markdown, clean_and_format_html
    from qwen_vl_utils import smart_resize
except ImportError as e:
    print(f"导入模块失败: {e}")
    print("请确保所有依赖已安装，并且模块文件位于同一目录")
    exit(1)


class DocumentParser:
    """
    文档解析器类，用于处理文档解析任务
    """
    
    def __init__(self, model_id="qwen-vl-max"):
        """
        初始化文档解析器
        
        Args:
            model_id (str): 模型ID，默认为"qwen-vl-max"
        """
        self.model_id = model_id
        self.api_key = os.getenv('DASHSCOPE_API_KEY')
        
        if not self.api_key:
            raise ValueError("请在.env文件中配置DASHSCOPE_API_KEY")
    
    def download_image(self, img_url, save_path=None, max_retries=3, timeout=10):
        """
        下载图像，添加超时设置和重试机制
        
        Args:
            img_url (str): 图像URL
            save_path (str, optional): 保存路径，默认为None
            max_retries (int, optional): 最大重试次数，默认为3
            timeout (int, optional): 超时时间，默认为10秒
            
        Returns:
            str: 保存的图像路径
        """
        print(f"下载图像: {img_url}")
        
        # 添加用户代理头，避免被网站屏蔽
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        }
        
        # 重试机制
        for retry in range(max_retries):
            try:
                response = requests.get(img_url, headers=headers, timeout=timeout)
                response.raise_for_status()  # 检查HTTP状态码
                
                if save_path is None:
                    # 确保文件名合法
                    save_path = os.path.basename(img_url).split('?')[0]  # 移除URL参数
                    # 确保文件名包含扩展名
                    if '.' not in save_path:
                        save_path += '.jpg'  # 默认使用jpg扩展名
                
                with open(save_path, 'wb') as f:
                    f.write(response.content)
                
                print(f"图像已保存到: {save_path}")
                return save_path
            except requests.exceptions.RequestException as e:
                print(f"第 {retry+1} 次下载失败: {e}")
                if retry == max_retries - 1:
                    print(f"多次下载失败，放弃下载")
                    raise
                print(f"{max_retries - retry - 1} 秒后重试...")
                time.sleep(1)
    
    def parse_document(self, image_path, output_format="html", visualize=True):
        """
        解析文档
        
        Args:
            image_path (str): 图像路径或URL
            output_format (str): 输出格式，可选值：html, markdown
            visualize (bool): 是否可视化结果
            
        Returns:
            str: 解析结果
        """
        # 处理图像URL
        if image_path.startswith("http"):
            try:
                image_path = self.download_image(image_path)
            except Exception as e:
                print(f"下载图像失败: {e}")
                return None
        
        # 检查文件是否存在
        if not os.path.exists(image_path):
            print(f"图像文件不存在: {image_path}")
            return None
        
        # 设置提示词
        if output_format == "html":
            prompt = "qwenvl html"
        elif output_format == "markdown":
            prompt = "qwenvl markdown"
        else:
            raise ValueError("输出格式只能是html或markdown")
        
        # 图片预处理
        print(f"解析文档: {image_path}")
        try:
            # 打开并转换图像格式
            image = Image.open(image_path)
            
            # 转换为RGB格式，确保兼容性
            if image.mode != 'RGB':
                print("转换图像格式为RGB...")
                image = image.convert('RGB')
            
            # 保存转换后的图像（覆盖原文件）
            temp_path = f"temp_{os.path.basename(image_path)}"
            image.save(temp_path, format='JPEG', quality=90)
            image_path = temp_path
            
            print(f"预处理完成，使用图像: {image_path}")
            print(f"图像尺寸: {image.size}")
            
        except Exception as e:
            print(f"图像预处理失败: {e}")
            return None
        
        # 调用API进行推理
        print("调用通义千问视觉大模型...")
        try:
            output = inference_with_api(image_path, prompt, model_id=self.model_id)
            print("模型调用成功")
        except Exception as e:
            print(f"API调用失败: {e}")
            # 清理临时文件
            if 'temp_path' in locals() and os.path.exists(temp_path):
                os.remove(temp_path)
            return None
        
        # 可视化结果
        if visualize:
            print("可视化结果...")
            try:
                if output_format == "html":
                    draw_bbox_html(image_path, output)
                else:
                    draw_bbox_markdown(image_path, output)
                print("可视化完成")
            except Exception as e:
                print(f"可视化失败: {e}")
        
        # 清理和格式化结果
        print("清理和格式化结果...")
        try:
            if output_format == "html":
                cleaned_output = clean_and_format_html(output)
                print("清理后的HTML:")
                print(cleaned_output)
            else:
                cleaned_output = output
                print("Markdown输出:")
                print(cleaned_output)
        except Exception as e:
            print(f"结果处理失败: {e}")
            cleaned_output = output  # 返回原始结果
        
        # 清理临时文件
        if 'temp_path' in locals() and os.path.exists(temp_path):
            os.remove(temp_path)
            print(f"清理临时文件: {temp_path}")
        
        return cleaned_output
    
    def batch_parse(self, image_paths, output_format="html", visualize=True):
        """
        批量解析文档
        
        Args:
            image_paths (list): 图像路径或URL列表
            output_format (str): 输出格式
            visualize (bool): 是否可视化结果
            
        Returns:
            dict: 解析结果字典，键为图像路径，值为解析结果
        """
        results = {}
        for img_path in image_paths:
            result = self.parse_document(img_path, output_format, visualize)
            results[img_path] = result
        
        return results


def main():
    """
    主函数
    """
    # 创建文档解析器实例
    doc_parser = DocumentParser()
    
    # 解析命令行参数或用户输入
    import argparse
    
    arg_parser = argparse.ArgumentParser(description='文档解析工具')
    arg_parser.add_argument('--image', '-i', type=str, help='图像路径或URL')
    arg_parser.add_argument('--format', '-f', type=str, choices=['html', 'markdown'], default='html', help='输出格式')
    arg_parser.add_argument('--no-visualize', action='store_true', help='不可视化结果')
    
    args = arg_parser.parse_args()
    
    # 如果没有提供图像路径，则询问用户
    if not args.image:
        print("=" * 50)
        print("文档解析工具")
        print("=" * 50)
        args.image = input("请输入图像路径或URL: ")
    
    # 解析文档
    print("=" * 50)
    print("开始解析文档")
    print("=" * 50)
    
    try:
        result = doc_parser.parse_document(
            args.image, 
            output_format=args.format, 
            visualize=not args.no_visualize
        )
        
        if result:
            print("\n" + "=" * 50)
            print("文档解析完成")
            print("=" * 50)
        else:
            print("\n" + "=" * 50)
            print("文档解析失败")
            print("=" * 50)
    except Exception as e:
        print(f"\n解析过程中出错: {e}")
        print("请检查输入参数或网络连接")


if __name__ == "__main__":
    main()
