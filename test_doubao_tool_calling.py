"""
测试豆包 API 的工具调用功能
验证是否支持 OpenAI 兼容的工具调用格式
"""
import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

# 配置豆包 API（使用环境变量方式）
ark_api_key = os.environ.get("ARK_API_KEY")
if not ark_api_key:
    print("❌ 错误：未找到ARK_API_KEY环境变量")
    print("💡 请在 .env 文件中设置：ARK_API_KEY=你的密钥")
    exit(1)

os.environ["OPENAI_API_KEY"] = ark_api_key
os.environ["OPENAI_BASE_URL"] = "https://ark.cn-beijing.volces.com/api/v3"

client = OpenAI()

print("=" * 80)
print("测试 1: OpenAI 格式的工具调用（Mem0 使用的格式）")
print("=" * 80)

try:
    response = client.chat.completions.create(
        model="doubao-1-5-pro-32k-250115",
        messages=[
            {
                "role": "system",
                "content": "You are a smart assistant who understands entities and their types in a given text. Extract all the entities from the text."
            },
            {
                "role": "user",
                "content": "张三和李四昨天去了北京，他们在那里参观了故宫和长城。"
            }
        ],
        tools=[{
            "type": "function",
            "function": {
                "name": "extract_entities",
                "description": "从文本中提取实体和关系",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "entities": {
                            "type": "array",
                            "items": {
                                "type": "object",
                                "properties": {
                                    "name": {"type": "string"},
                                    "type": {"type": "string"}
                                }
                            }
                        }
                    },
                    "required": ["entities"]
                }
            }
        }],
        temperature=0.0
    )
    
    print("✅ 请求成功！")
    print(f"返回的消息数量: {len(response.choices[0].message.content or '')}")
    print(f"完整响应: {response.choices[0].message}")
    
    if hasattr(response.choices[0].message, 'tool_calls') and response.choices[0].message.tool_calls:
        print("✅ 检测到 tool_calls！")
        for tool_call in response.choices[0].message.tool_calls:
            print(f"  工具名称: {tool_call.function.name}")
            print(f"  工具参数: {tool_call.function.arguments}")
    else:
        print("❌ 未检测到 tool_calls")
        print(f"返回内容: {response.choices[0].message.content}")
        
except Exception as e:
    print(f"❌ 请求失败: {e}")

print("\n" + "=" * 80)
print("测试 2: 豆包官方文档格式的工具调用")
print("=" * 80)

try:
    response = client.chat.completions.create(
        model="doubao-1-5-pro-32k-250115",
        messages=[
            {
                "role": "user",
                "content": "计算1+2+3的结果"
            }
        ],
        tools=[{
            "type": "code",
            "name": "calculator",
            "parameters": {
                "inputs": ["1+2+3"]
            }
        }]
    )
    
    print("✅ 请求成功！")
    print(f"返回内容: {response.choices[0].message.content}")
    
    if hasattr(response.choices[0].message, 'tool_calls') and response.choices[0].message.tool_calls:
        print("✅ 检测到 tool_calls！")
    else:
        print("❌ 未检测到 tool_calls")
        
except Exception as e:
    print(f"❌ 请求失败: {e}")

print("\n" + "=" * 80)
print("测试 3: 简化的 OpenAI 格式（不使用 JSON Schema）")
print("=" * 80)

try:
    response = client.chat.completions.create(
        model="doubao-1-5-pro-32k-250115",
        messages=[
            {
                "role": "system",
                "content": "You are a smart assistant who understands entities and their types in a given text. Extract all the entities from the text."
            },
            {
                "role": "user",
                "content": "张三和李四昨天去了北京，他们在那里参观了故宫和长城。"
            }
        ],
        tools=[{
            "type": "function",
            "function": {
                "name": "extract_entities",
                "description": "从文本中提取实体和关系"
            }
        }],
        temperature=0.0
    )
    
    print("✅ 请求成功！")
    print(f"返回内容: {response.choices[0].message.content}")
    
    if hasattr(response.choices[0].message, 'tool_calls') and response.choices[0].message.tool_calls:
        print("✅ 检测到 tool_calls！")
        for tool_call in response.choices[0].message.tool_calls:
            print(f"  工具名称: {tool_call.function.name}")
            print(f"  工具参数: {tool_call.function.arguments}")
    else:
        print("❌ 未检测到 tool_calls")
        
except Exception as e:
    print(f"❌ 请求失败: {e}")

print("\n" + "=" * 80)
print("测试总结")
print("=" * 80)
print("如果测试 1 返回了 tool_calls，说明豆包完全兼容 OpenAI 格式，Mem0 图功能应该可以工作。")
print("如果测试 1 失败但测试 2 成功，说明豆包使用不同的工具调用格式，需要适配。")
print("如果所有测试都失败，说明豆包的 OpenAI 兼容接口可能不支持工具调用。")
