"""
详细测试记忆添加和图数据写入流程
"""
import os
import logging
from mem0 import Memory
from dotenv import load_dotenv

load_dotenv()

# 启用详细日志
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

print("=" * 80)
print("🧪 详细测试：记忆添加和图数据写入")
print("=" * 80)

try:
    ark_api_key = os.environ.get("ARK_API_KEY")
    if not ark_api_key:
        print("\n❌ 错误：未找到ARK_API_KEY环境变量")
        exit(1)
    
    os.environ["OPENAI_API_KEY"] = ark_api_key
    os.environ["OPENAI_BASE_URL"] = "https://ark.cn-beijing.volces.com/api/v3"
    
    config = {
        "vector_store": {
            "provider": "qdrant",
            "config": {
                "path": "./qdrant_test_db",
                "embedding_model_dims": 384
            }
        },
        "graph_store": {
            "provider": "neo4j",
            "config": {
                "url": "bolt://localhost:7687",
                "username": "neo4j",
                "password": "mem0password",
                "base_label": True
            },
            "threshold": 0.7
        },
        "embedder": {
            "provider": "huggingface",
            "config": {
                "model": "sentence-transformers/all-MiniLM-L6-v2"
            }
        },
        "llm": {
            "provider": "openai",
            "config": {
                "model": "doubao-1-5-pro-32k-250115",
                "temperature": 0.0
            }
        }
    }
    
    print("\n🔄 正在初始化 Mem0...")
    memory = Memory.from_config(config)
    
    print("✅ Mem0 初始化成功")
    print(f"  - 图功能启用: {memory.enable_graph}")
    
    if hasattr(memory, 'graph'):
        print(f"  - 图存储类型: {type(memory.graph).__name__}")
        print(f"  - 图存储节点标签: {memory.graph.node_label}")
    
    print("\n" + "=" * 80)
    print("📝 测试：添加单条记忆")
    print("=" * 80)
    
    test_memory = "张三和李四昨天去了北京，他们在那里参观了故宫和长城。"
    print(f"\n添加记忆: {test_memory}")
    
    result = memory.add(
        test_memory,
        user_id="test_user",
        metadata={"source": "test"}
    )
    
    print(f"\n✅ 记忆添加完成")
    print(f"  - 返回结果: {result}")
    
    print("\n" + "=" * 80)
    print("🔍 检查 Neo4j 数据")
    print("=" * 80)
    
    from neo4j import GraphDatabase
    
    driver = GraphDatabase.driver(
        "bolt://localhost:7687",
        auth=("neo4j", "mem0password")
    )
    
    with driver.session() as session:
        # 检查节点数量
        result = session.run("MATCH (n) RETURN count(n) as count")
        node_count = result.single()["count"]
        print(f"\n📊 节点总数: {node_count}")
        
        # 检查关系数量
        result = session.run("MATCH ()-[r]->() RETURN count(r) as count")
        rel_count = result.single()["count"]
        print(f"📊 关系总数: {rel_count}")
        
        if node_count > 0:
            print("\n📋 所有节点:")
            result = session.run("MATCH (n) RETURN n LIMIT 10")
            for record in result:
                node = record["n"]
                print(f"  - 标签: {list(node.labels)}")
                print(f"    属性: {list(node.keys())}")
        
        if rel_count > 0:
            print("\n📋 所有关系:")
            result = session.run("MATCH (a)-[r]->(b) RETURN a, type(r) as rel_type, b LIMIT 10")
            for record in result:
                a = record["a"]
                rel_type = record["rel_type"]
                b = record["b"]
                print(f"  - {list(a.labels)} --[{rel_type}]--> {list(b.labels)}")
    
    driver.close()
    
    print("\n" + "=" * 80)
    print("✅ 测试完成")
    print("=" * 80)
    
except Exception as e:
    print(f"\n❌ 发生错误: {e}")
    import traceback
    traceback.print_exc()
