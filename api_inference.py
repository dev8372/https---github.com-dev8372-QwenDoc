import os
import dashscope


# @title inference function with API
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