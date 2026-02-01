"""
修改后的图功能测试脚本
使用 Python 计算向量相似度，而不是依赖 Neo4j 的向量函数
"""
import os
import numpy as np
from mem0 import Memory
from dotenv import load_dotenv

load_dotenv()

print("=" * 80)
print("🧪 Mem0^g 图功能测试（Python 向量相似度计算）")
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
    
    # 修改图实现，使用 Python 计算向量相似度
    if hasattr(memory, 'graph') and hasattr(memory.graph, 'graph'):
        from neo4j import GraphDatabase
        
        # 保存原始的 query 方法
        original_query = memory.graph.graph.query
        
        # 创建新的 query 方法
        def patched_query(query, params=None):
            """修改后的查询方法，将向量相似度计算移到 Python 端"""
            if params is None:
                params = {}
            
            # 检查是否包含向量相似度查询
            if 'vector.similarity.cosine' in query:
                print("  🔄 检测到向量相似度查询，使用 Python 计算...")
                
                # 提取查询参数
                n_embedding = params.get('n_embedding', [])
                threshold = params.get('threshold', 0.7)
                user_id = params.get('user_id')
                limit = params.get('limit', 100)
                
                # 先获取所有节点
                node_query = """
                MATCH (n:__Entity__)
                WHERE n.embedding IS NOT NULL
                """
                if user_id:
                    node_query += " AND n.user_id = $user_id"
                
                node_query += """
                RETURN n.name AS name, n.embedding AS embedding, elementId(n) AS id
                """
                
                nodes = original_query(node_query, {"user_id": user_id})
                
                # 在 Python 中计算余弦相似度
                results = []
                for node in nodes:
                    node_embedding = np.array(node['embedding'])
                    query_embedding = np.array(n_embedding)
                    
                    # 计算余弦相似度
                    similarity = np.dot(node_embedding, query_embedding) / (
                        np.linalg.norm(node_embedding) * np.linalg.norm(query_embedding)
                    )
                    
                    if similarity >= threshold:
                        results.append({
                            'name': node['name'],
                            'id': node['id'],
                            'similarity': float(similarity)
                        })
                
                # 按相似度排序
                results.sort(key=lambda x: x['similarity'], reverse=True)
                results = results[:limit]
                
                # 查询这些节点的关系
                if results:
                    node_ids = [r['id'] for r in results]
                    rel_query = """
                    MATCH (n:__Entity__)-[r]->(m:__Entity__)
                    WHERE elementId(n) IN $node_ids
                    RETURN n.name AS source, elementId(n) AS source_id, type(r) AS relationship, 
                           elementId(r) AS relation_id, m.name AS destination, elementId(m) AS destination_id
                    UNION
                    MATCH (n:__Entity__)<-[r]-(m:__Entity__)
                    WHERE elementId(n) IN $node_ids
                    RETURN m.name AS source, elementId(m) AS source_id, type(r) AS relationship,
                           elementId(r) AS relation_id, n.name AS destination, elementId(n) AS destination_id
                    """
                    
                    relations = original_query(rel_query, {"node_ids": node_ids})
                    
                    # 添加相似度信息
                    for rel in relations:
                        for result in results:
                            if rel['source_id'] == result['id']:
                                rel['similarity'] = result['similarity']
                                break
                    
                    return relations
                
                return []
            else:
                # 非向量查询，使用原始方法
                return original_query(query, params)
        
        # 替换 query 方法
        memory.graph.graph.query = patched_query
        print("✅ 已修改图实现，使用 Python 计算向量相似度")
    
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
    print("✅ 所有测试完成")
    print("=" * 80)
    
except Exception as e:
    print(f"\n❌ 发生错误: {e}")
    import traceback
    traceback.print_exc()
