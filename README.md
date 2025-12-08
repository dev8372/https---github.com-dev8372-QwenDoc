# 基于通义千问视觉大模型的文档解析系统

## 项目简介

本项目旨在利用通义千问视觉大模型的强大能力，实现高质量的文档解析功能，支持多种输出格式，为用户提供便捷的文档处理工具。通过该系统，用户可以将文档图像转换为结构化的HTML或Markdown格式，便于后续处理和分析。

### 技术栈

- **编程语言**：Python 3
- **核心库**：dashscope（调用通义千问API）、PIL（图像处理）、BeautifulSoup（HTML解析）、dotenv（环境变量管理）
- **API服务**：通义千问视觉大模型API
- **其他依赖**：requests、qwen-vl-utils等

### 核心功能

1. **文档解析**：将文档图像转换为HTML或Markdown格式，保留文档的结构和内容
2. **多源输入**：支持本地图像文件和网络图像URL输入
3. **可视化结果**：显示文档中各元素的bounding boxes，直观展示解析效果
4. **HTML清理**：自动清理和格式化解析后的HTML内容，提高可读性
5. **灵活配置**：支持命令行参数和交互式输入，满足不同使用场景
6. **稳定可靠**：添加了超时设置和重试机制，提高系统稳定性

### 适用场景

1. **文档数字化**：将纸质文档转换为结构化的电子文档
2. **信息提取**：从复杂文档中提取关键信息
3. **文档分析**：分析文档结构和内容
4. **自动化处理**：结合其他系统实现文档自动化处理流程
5. **内容转换**：将文档图像转换为可编辑的文本格式

## 安装依赖

### 使用uv命令安装依赖
```bash
uv install requests pillow beautifulsoup4 python-dotenv dashscope qwen-vl-utils qwen-agent transformers openai
```

### 使用pip命令安装依赖
```bash
pip install requests pillow beautifulsoup4 python-dotenv dashscope qwen-vl-utils qwen-agent transformers openai
```

## 使用方法

### 1. 配置环境变量
在`.env`文件中配置通义千问API密钥：
```
DASHSCOPE_API_KEY=your_api_key_here
```

### 2. 运行程序

#### 方式一：使用命令行参数
```bash
# 使用本地图像
python document_parser.py -i "179729.jpg" -f html

# 使用网络图像
python document_parser.py -i "https://example.com/image.jpg" -f markdown

# 不显示可视化结果
python document_parser.py -i "image.jpg" --no-visualize
```

#### 方式二：交互式输入
```bash
python document_parser.py
```
然后根据提示输入图像路径或URL。

## 项目结构
```
QwenDoc/
├── document_parser.py    # 主程序，提供文档解析接口
├── api_inference.py      # API推理功能实现
├── visualization_utils.py # 可视化工具函数
├── requirements_install.py # 依赖安装脚本
├── html_parsing_demo.py  # HTML格式解析示例
├── markdown_parsing_demo.py # Markdown格式解析示例
├── .env                 # 环境变量文件
├── 179729.jpg           # 示例图像
├── pyproject.toml        # 项目配置文件
├── requirements.txt      # 依赖列表
└── README.md            # 项目说明文档
```

## 功能说明

### 1. 文档解析
调用通义千问视觉大模型，将文档图像转换为结构化的HTML或Markdown格式，保留文档的布局和内容信息。

### 2. 可视化
在图像上绘制各元素的bounding boxes，直观展示模型对文档结构的理解。

### 3. HTML清理
自动清理解析后的HTML内容，移除不必要的属性和样式，生成格式清晰、易于阅读的HTML。

### 4. 网络图片处理
支持从网络下载图片，并添加了超时设置和重试机制，提高下载成功率。

### 5. 图像预处理
自动将图像转换为RGB格式，并调整图像质量，确保模型能正确处理。

## 示例

### 示例1：使用本地图像
```bash
python document_parser.py -i "179729.jpg" -f html
```

### 示例2：使用网络图像
```bash
python document_parser.py -i "https://example.com/image.jpg" -f markdown
```

### 示例3：不显示可视化结果
```bash
python document_parser.py -i "179729.jpg" --no-visualize
```

## 注意事项

1. 请确保已配置正确的API密钥
2. 网络图像需要确保网络连接正常
3. 大型图像可能会导致解析时间较长
4. 复杂文档可能需要调整模型参数以获得更好的效果
5. 建议使用高分辨率、清晰的图像以获得最佳解析效果

## 扩展建议

1. 添加批量处理功能，支持同时解析多张图像
2. 实现结果保存功能，将解析结果保存到文件
3. 添加GUI界面，提高用户体验
4. 支持更多输出格式，如JSON、PDF等
5. 优化图像预处理，提高解析精度

## 许可证

本项目采用MIT许可证，详见LICENSE文件。