"""
测试图搜索功能
直接调用 graph.search() 方法
"""
import os
from mem0 import Memory
from dotenv import load_dotenv

load_dotenv()

print("=" * 80)
print("🔍 测试图搜索功能")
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
    
    # 应用 patch
    if hasattr(memory, 'graph') and hasattr(memory.graph, 'graph'):
        import numpy as np
        from neo4j import GraphDatabase
        
        original_query = memory.graph.graph.query
        
        def patched_query(query, params=None):
            if params is None:
                params = {}
            
            if 'vector.similarity.cosine' in query:
                print("  🔄 检测到向量相似度查询，使用 Python 计算...")
                
                n_embedding = params.get('n_embedding', [])
                threshold = params.get('threshold', 0.7)
                user_id = params.get('user_id')
                limit = params.get('limit', 100)
                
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
                
                results = []
                for node in nodes:
                    node_embedding = np.array(node['embedding'])
                    query_embedding = np.array(n_embedding)
                    
                    similarity = np.dot(node_embedding, query_embedding) / (
                        np.linalg.norm(node_embedding) * np.linalg.norm(query_embedding)
                    )
                    
                    if similarity >= threshold:
                        results.append({
                            'name': node['name'],
                            'id': node['id'],
                            'similarity': float(similarity)
                        })
                
                results.sort(key=lambda x: x['similarity'], reverse=True)
                results = results[:limit]
                
                print(f"  📊 找到 {len(results)} 个相似节点:")
                for r in results[:5]:
                    print(f"    - {r['name']}: {r['similarity']:.4f}")
                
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
                    
                    print(f"  📊 找到 {len(relations)} 个关系:")
                    for rel in relations[:10]:
                        print(f"    - {rel['source']} --[{rel['relationship']}]--> {rel['destination']}")
                    
                    for rel in relations:
                        for result in results:
                            if rel['source_id'] == result['id']:
                                rel['similarity'] = result['similarity']
                                break
                    
                    return relations
                
                return []
            else:
                return original_query(query, params)
        
        memory.graph.graph.query = patched_query
        print("✅ 已修改图实现，使用 Python 计算向量相似度")
    
    print("\n" + "=" * 80)
    print("🔍 测试 1: 直接调用 graph.search()")
    print("=" * 80)
    
    query = "张三去了哪里？"
    print(f"\n搜索查询: {query}")
    
    graph_result = memory.graph.search(
        query=query,
        filters={"user_id": "test_user"},
        limit=10
    )
    
    print(f"\n✅ 图搜索完成")
    print(f"  - 返回类型: {type(graph_result)}")
    print(f"  - 返回结果数量: {len(graph_result)}")
    
    if graph_result:
        print(f"\n📊 图关系结果:")
        for i, relation in enumerate(graph_result):
            print(f"  [{i}] {relation}")
    else:
        print(f"\n⚠️ 没有返回图关系")
    
    print("\n" + "=" * 80)
    print("🔍 测试 2: 调用 memory.search()")
    print("=" * 80)
    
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
    
    print("\n" + "=" * 80)
    print("✅ 所有测试完成")
    print("=" * 80)
    
except Exception as e:
    print(f"\n❌ 发生错误: {e}")
    import traceback
    traceback.print_exc()
