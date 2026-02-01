import os
from mem0 import Memory
from dotenv import load_dotenv

load_dotenv()

print("=" * 60)
print("🧪 Mem0^g 图功能测试脚本")
print("=" * 60)

try:
    ark_api_key = os.environ.get("ARK_API_KEY")
    if not ark_api_key:
        print("\n❌ 错误：未找到ARK_API_KEY环境变量")
        print("💡 请设置环境变量：export ARK_API_KEY=你的密钥")
        exit(1)
    
    os.environ["OPENAI_API_KEY"] = ark_api_key
    os.environ["OPENAI_BASE_URL"] = "https://ark.cn-beijing.volces.com/api/v3"
    
    print("\n📋 配置信息：")
    print(f"   - LLM API: 豆包 (doubao-1-5-pro-32k-250115)")
    print(f"   - 嵌入模型: sentence-transformers/all-MiniLM-L6-v2")
    print(f"   - 向量数据库: Qdrant")
    print(f"   - 图数据库: Neo4j (bolt://localhost:7687)")
    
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
            "path": "./graph_test_data"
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
                "path": "./qdrant_test_db",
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
    print("📝 测试1：添加包含实体和关系的记忆")
    print("=" * 60)
    
    test_memories = [
        "张三是我的大学同学，我们一起在北京大学学习计算机科学。",
        "李四是张三的朋友，他们在同一个公司工作。",
        "王五是我的邻居，他是一名医生。",
        "张三和李四经常一起去健身房锻炼。",
        "王五和张三也是朋友，他们经常一起打篮球。"
    ]
    
    print(f"\n📥 添加 {len(test_memories)} 条记忆...")
    for i, mem in enumerate(test_memories, 1):
        print(f"   {i}. {mem}")
        result = memory.add(mem, user_id="test_user", metadata={"test": True})
        print(f"      ✅ 添加成功 - Memory ID: {result.get('id', 'N/A')}")
    
    print("\n" + "=" * 60)
    print("🔍 测试2：查询记忆并检查图关系")
    print("=" * 60)
    
    queries = [
        "张三的朋友是谁？",
        "王五的职业是什么？",
        "张三和李四有什么共同爱好？"
    ]
    
    for i, query in enumerate(queries, 1):
        print(f"\n❓ 查询 {i}: {query}")
        results = memory.search(query, user_id="test_user", limit=3)
        
        # 处理返回格式：可能是字典或列表
        if isinstance(results, dict):
            actual_results = results.get("results", [])
            relations = results.get("relations", [])
        else:
            actual_results = results if results else []
            relations = []
        
        print(f"\n📊 查询结果（共 {len(actual_results)} 条）")
        for j, result in enumerate(actual_results, 1):
            print(f"\n   结果 {j}:")
            
            # 处理不同的结果格式
            if isinstance(result, dict):
                print(f"      📝 内容: {result.get('memory', 'N/A')}")
                print(f"      🆔 ID: {result.get('id', 'N/A')}")
                print(f"      📊 分数: {result.get('score', 'N/A')}")
            elif isinstance(result, str):
                print(f"      📝 内容: {result}")
            else:
                print(f"      📝 内容: {str(result)[:100]}")
            
            if relations:
                print(f"      🔗 图关系（{len(relations)} 个）：")
                for k, rel in enumerate(relations, 1):
                    print(f"         {k}. {rel}")
            else:
                print(f"      🔗 图关系: 未返回")
    
    print("\n" + "=" * 60)
    print("📊 测试3：获取所有记忆并检查图关系")
    print("=" * 60)
    
    all_memories = memory.get_all(user_id="test_user")
    
    # 处理返回格式：可能是字典或列表
    if isinstance(all_memories, dict):
        actual_memories = all_memories.get("results", [])
        all_relations = all_memories.get("relations", [])
    else:
        actual_memories = all_memories if all_memories else []
        all_relations = []
    
    print(f"\n📋 总共有 {len(actual_memories)} 条记忆")
    
    relations_count = 0
    for i, mem in enumerate(actual_memories, 1):
        # 处理不同的记忆格式
        if isinstance(mem, dict):
            relations = mem.get('relations', [])
            if relations:
                relations_count += 1
                print(f"\n✅ 记忆 {i} 有图关系（{len(relations)} 个）：")
                print(f"   📝 内容: {mem.get('memory', 'N/A')[:50]}...")
                print(f"   🔗 关系: {relations}")
        elif isinstance(mem, str):
            print(f"\n📝 记忆 {i}: {mem[:50]}...")
    
    if all_relations:
        print(f"\n📈 统计：{relations_count}/{len(actual_memories)} 条记忆包含图关系")
        print(f"📊 总图关系数：{len(all_relations)} 个")
    else:
        print(f"\n📈 统计：{relations_count}/{len(actual_memories)} 条记忆包含图关系")
        print(f"⚠️ 未返回独立的图关系数据")
    
    print("\n" + "=" * 60)
    print("✅ 测试完成！")
    print("=" * 60)
    
    if relations_count > 0:
        print("\n🎉 恭喜！图功能正常工作！")
        print(f"   - 成功提取了 {relations_count} 条记忆的图关系")
    else:
        print("\n⚠️ 注意：未检测到图关系")
        print("   可能的原因：")
        print("   1. Neo4j 未正确启动或连接失败")
        print("   2. 记忆内容不够丰富，无法提取实体关系")
        print("   3. LLM 返回的图数据格式不符合预期")
        print("\n   建议：")
        print("   - 检查 Neo4j 是否运行：docker ps | findstr neo4j")
        print("   - 查看 Neo4j 日志：docker logs neo4j")
        print("   - 尝试添加更多包含明确实体关系的记忆")

except Exception as e:
    print(f"\n❌ 测试失败：{e}")
    import traceback
    traceback.print_exc()
