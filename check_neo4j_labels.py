"""
检查 Neo4j 中的节点标签和属性
"""
from neo4j import GraphDatabase

print("=" * 80)
print("🔍 检查 Neo4j 节点详细信息")
print("=" * 80)

uri = "bolt://localhost:7687"
username = "neo4j"
password = "mem0password"

try:
    driver = GraphDatabase.driver(uri, auth=(username, password))
    driver.verify_connectivity()
    print("✅ 成功连接到 Neo4j 数据库\n")
    
    with driver.session() as session:
        # 检查所有节点及其标签
        print("📊 所有节点及其标签:")
        result = session.run("MATCH (n) RETURN labels(n) as labels, properties(n) as props LIMIT 10")
        for record in result:
            labels = record["labels"]
            props = record["props"]
            print(f"  标签: {labels}")
            print(f"  属性: {list(props.keys())}")
            if 'embedding' in props:
                print(f"  嵌入维度: {len(props['embedding'])}")
            print()
        
        # 检查是否有 __Entity__ 标签的节点
        print("\n📊 检查 __Entity__ 标签:")
        result = session.run("MATCH (n:__Entity__) RETURN count(n) as count")
        count = result.single()["count"]
        print(f"  __Entity__ 节点数量: {count}")
        
        # 检查所有不同的标签
        print("\n📊 所有不同的标签:")
        result = session.run("MATCH (n) RETURN DISTINCT labels(n) as labels")
        for record in result:
            labels = record["labels"]
            print(f"  - {labels}")
        
        # 检查是否有 embedding 属性
        print("\n📊 检查 embedding 属性:")
        result = session.run("MATCH (n) WHERE n.embedding IS NOT NULL RETURN count(n) as count")
        count = result.single()["count"]
        print(f"  有 embedding 属性的节点数量: {count}")
        
        # 显示一个有 embedding 的节点
        if count > 0:
            print("\n📊 示例节点（有 embedding）:")
            result = session.run("MATCH (n) WHERE n.embedding IS NOT NULL RETURN n LIMIT 1")
            record = result.single()
            node = record["n"]
            print(f"  标签: {list(node.labels)}")
            print(f"  属性: {dict(node)}")
            if 'embedding' in node:
                print(f"  嵌入向量（前5个）: {node['embedding'][:5]}")
    
    driver.close()
    
except Exception as e:
    print(f"❌ 连接失败: {e}")
    import traceback
    traceback.print_exc()
