"""
调试版本的图功能测试
添加详细的日志输出，追踪 Mem0 的执行流程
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
print("🧪 Mem0^g 图功能调试测试")
print("=" * 80)

try:
    ark_api_key = os.environ.get("ARK_API_KEY")
    if not ark_api_key:
        print("\n❌ 错误：未找到ARK_API_KEY环境变量")
        print("💡 请设置环境变量：export ARK_API_KEY=你的密钥")
        exit(1)
    
    os.environ["OPENAI_API_KEY"] = ark_api_key
    os.environ["OPENAI_BASE_URL"] = "https://ark.cn-beijing.volces.com/api/v3"
    
    print(f"\n✅ API Key 已配置: {ark_api_key[:20]}...")
    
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
                "password": "mem0password"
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
    
    print("\n📋 配置信息:")
    print(f"  - 图存储提供商: {config['graph_store']['provider']}")
    print(f"  - Neo4j URL: {config['graph_store']['config']['url']}")
    print(f"  - 图相似度阈值: {config['graph_store']['threshold']}")
    print(f"  - 嵌入模型: {config['embedder']['config']['model']}")
    print(f"  - LLM 模型: {config['llm']['config']['model']}")
    
    print("\n🔄 正在初始化 Mem0...")
    memory = Memory.from_config(config)
    
    print("✅ Mem0 初始化成功")
    print(f"  - 图功能启用: {memory.enable_graph}")
    
    if hasattr(memory, 'graph'):
        print(f"  - 图存储类型: {type(memory.graph).__name__}")
        if hasattr(memory.graph, 'store'):
            print(f"  - 图存储实例: {type(memory.graph.store).__name__}")
    
    print("\n" + "=" * 80)
    print("📝 测试 1: 添加单条记忆")
    print("=" * 80)
    
    test_memory = "张三和李四昨天去了北京，他们在那里参观了故宫和长城。"
    print(f"\n添加记忆: {test_memory}")
    
    result = memory.add(
        test_memory,
        user_id="test_user",
        metadata={"source": "test"}
    )
    
    print(f"\n✅ 记忆添加成功")
    print(f"  - 返回结果: {result}")
    
    print("\n" + "=" * 80)
    print("📝 测试 2: 批量添加记忆")
    print("=" * 80)
    
    test_memories = [
        "王五是一名软件工程师，他在字节跳动工作。",
        "赵六喜欢打篮球，每周都会和朋友一起打球。",
        "钱七是上海人，现在在深圳工作。",
        "孙八和周九是大学同学，他们一起创业开了一家咖啡店。"
    ]
    
    print(f"\n批量添加 {len(test_memories)} 条记忆...")
    
    results = []
    for mem in test_memories:
        result = memory.add(
            mem,
            user_id="test_user",
            metadata={"source": "test_batch"}
        )
        results.append(result)
    
    print(f"\n✅ 批量添加成功")
    print(f"  - 添加数量: {len(results)}")
    
    print("\n" + "=" * 80)
    print("🔍 测试 3: 搜索记忆（包含图关系）")
    print("=" * 80)
    
    query = "张三去了哪里？"
    print(f"\n搜索查询: {query}")
    
    search_result = memory.search(
        query=query,
        user_id="test_user",
        limit=5
    )
    
    print(f"\n✅ 搜索完成")
    print(f"  - 返回类型: {type(search_result)}")
    
    if isinstance(search_result, dict):
        if "results" in search_result:
            print(f"  - 记忆结果数量: {len(search_result['results'])}")
            for i, result in enumerate(search_result['results']):
                print(f"    [{i}] {result.get('memory', 'N/A')}")
        
        if "relations" in search_result:
            print(f"  - 图关系数量: {len(search_result['relations'])}")
            if search_result['relations']:
                for i, relation in enumerate(search_result['relations']):
                    print(f"    [{i}] {relation}")
            else:
                print("    ⚠️ 没有返回图关系")
    else:
        print(f"  - 搜索结果: {search_result}")
    
    print("\n" + "=" * 80)
    print("🔍 测试 4: 直接调用图搜索")
    print("=" * 80)
    
    if hasattr(memory, 'graph'):
        print(f"\n直接调用 graph.search()...")
        
        graph_result = memory.graph.search(
            query=query,
            filters={"user_id": "test_user"},
            limit=10
        )
        
        print(f"\n✅ 图搜索完成")
        print(f"  - 返回类型: {type(graph_result)}")
        print(f"  - 返回结果: {graph_result}")
    else:
        print("\n❌ Memory 对象没有 graph 属性")
    
    print("\n" + "=" * 80)
    print("✅ 所有测试完成")
    print("=" * 80)
    
except Exception as e:
    print(f"\n❌ 发生错误: {e}")
    import traceback
    traceback.print_exc()
