#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
提取Jupyter Notebook中的代码块并保存为单独的Python文件
"""

import json
import os


def extract_code_blocks(ipynb_path, output_dir):
    """
    提取ipynb文件中的代码块并保存为单独的Python文件
    
    Args:
        ipynb_path (str): ipynb文件路径
        output_dir (str): 输出目录
    """
    # 读取ipynb文件
    with open(ipynb_path, 'r', encoding='utf-8') as f:
        nb = json.load(f)
    
    # 创建输出目录
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    # 提取代码块
    code_blocks = []
    for i, cell in enumerate(nb['cells']):
        if cell['cell_type'] == 'code':
            code_blocks.append({
                'index': i,
                'source': ''.join(cell['source'])
            })
    
    # 保存代码块
    for i, block in enumerate(code_blocks):
        filename = f"code_block_{i+1:02d}.py"
        filepath = os.path.join(output_dir, filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(block['source'])
        
        print(f"已保存代码块 {i+1} 到 {filepath}")
    
    print(f"\n共提取 {len(code_blocks)} 个代码块")


if __name__ == "__main__":
    ipynb_file = "document_parsing.ipynb"
    output_directory = "code_blocks"
    extract_code_blocks(ipynb_file, output_directory)
