from mem0 import Memory
import os

# 1. 基础配置：启用图增强+本地存储
mem0g_config = {
    # 启用图增强模块（Mem0^g核心开关）
    "graph": {
        "enabled": True,  # 必须设为True，开启图增强
        "store": "networkx",  # 本地轻量图存储（无需Neo4j，新手友好）
        "embedding_model": "sentence-transformers/all-MiniLM-L6-v2",  # 轻量嵌入模型（纯CPU可运行）
        "similarity_threshold": 0.7  # 图节点相似度阈值（适配历史事件匹配）
    },
    # 存储配置：本地文件存储（避免数据库依赖）
    "storage": {
        "type": "json",  # 本地JSON文件存储记忆数据
        "path": "./mem0g_memory_data"  # 记忆数据存储路径（自动创建）
    },
    # LLM配置（可选：本地/API，优先API降低硬件压力）
    "llm": {
        "provider": "ollama",  # 本地LLM用ollama，API用openai/anthropic等
        "config": {
            "model": "qwen3:7b",  # 本地部署的Qwen3（需先装ollama）
            "base_url": "http://localhost:11434",  # ollama默认地址
            "temperature": 0.1  # 生成更精准，适配史实检索
        }
    }
}

# 2. 初始化Mem0^g实例（验证部署）
try:
    memory = Memory.from_config(mem0g_config)
    print("✅ Mem0^g（图增强版本）初始化成功！")
except Exception as e:
    print(f"❌ 初始化失败：{e}")
