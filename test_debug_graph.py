import os
from mem0 import Memory
from dotenv import load_dotenv

load_dotenv()

print("=" * 60)
print("🔍 Mem0^g 图功能调试脚本")
print("=" * 60)

try:
    ark_api_key = os.environ.get("ARK_API_KEY")
    if not ark_api_key:
        print("\n❌ 错误：未找到ARK_API_KEY环境变量")
        print("💡 请设置环境变量：export ARK_API_KEY=你的密钥")
        exit(1)
    
    os.environ["OPENAI_API_KEY"] = ark_api_key
    os.environ["OPENAI_BASE_URL"] = "https://ark.cn-beijing.volces.com/api/v3"
    
    print("\n🔧 初始化 Mem0^g...")
    config = {
        "graph": {
            "enabled": True,
            "store": "default",
            "embedding_model": "sentence-transformers/all-MiniLM-L6-v2",
            "similarity_threshold": 0.7,
            "config": {
                "url": "bolt://localhost:7687",
                "username": "neo4j",
                "password": "mem0password"
            }
        },
        "storage": {
            "type": "json",
            "path": "./debug_graph_data"
        },
        "embedder": {
            "provider": "huggingface",
            "config": {
                "model": "sentence-transformers/all-MiniLM-L6-v2"
            }
        },
        "vector_store": {
            "provider": "qdrant",
            "config": {
                "path": "./qdrant_debug_db",
                "embedding_model_dims": 384
            }
        },
        "llm": {
            "provider": "openai",
            "config": {
                "model": "doubao-1-5-pro-32k-250115",
                "temperature": 0.7,
                "max_tokens": 1000
            }
        }
    }
    
    memory = Memory.from_config(config)
    print("✅ Mem0^g 初始化成功！")
    
    print("\n" + "=" * 60)
    print("📝 测试：添加记忆并查看图存储")
    print("=" * 60)
    
    test_memory = "张三是我的大学同学，我们一起在北京大学学习计算机科学。"
    
    print(f"\n📥 添加记忆：{test_memory}")
    result = memory.add(test_memory, user_id="debug_user", metadata={"test": True})
    print(f"\n✅ 添加结果：{result}")
    
    print("\n" + "=" * 60)
    print("🔍 检查 Neo4j 中的数据")
    print("=" * 60)
    
    all_memories = memory.get_all(user_id="debug_user")
    
    if isinstance(all_memories, dict):
        actual_memories = all_memories.get("results", [])
        all_relations = all_memories.get("relations", [])
    else:
        actual_memories = all_memories if all_memories else []
        all_relations = []
    
    print(f"\n📋 总记忆数：{len(actual_memories)}")
    print(f"📊 总关系数：{len(all_relations) if all_relations else 0}")
    
    if all_relations:
        print(f"\n🔗 图关系数据：")
        for i, rel in enumerate(all_relations, 1):
            print(f"   {i}. {rel}")
    else:
        print(f"\n⚠️ 未返回图关系数据")
    
    print("\n" + "=" * 60)
    print("💡 可能的原因：")
    print("   1. LLM 没有正确提取实体和关系")
    print("   2. 图存储的 add 方法没有被调用")
    print("   3. Neo4j 连接失败")
    print("   4. 图功能虽然启用，但实际没有工作")
    print("=" * 60)

except Exception as e:
    print(f"\n❌ 测试失败：{e}")
    import traceback
    traceback.print_exc()
