"""
简化版本的 Neo4j 节点检查
"""
from neo4j import GraphDatabase

uri = "bolt://localhost:7687"
username = "neo4j"
password = "mem0password"

try:
    driver = GraphDatabase.driver(uri, auth=(username, password))
    driver.verify_connectivity()
    print("✅ 连接成功\n")
    
    with driver.session() as session:
        # 检查 __Entity__ 标签
        result = session.run("MATCH (n:__Entity__) RETURN count(n) as count")
        count = result.single()["count"]
        print(f"__Entity__ 节点数量: {count}")
        
        # 检查所有标签
        result = session.run("MATCH (n) RETURN DISTINCT labels(n) as labels")
        labels = [record["labels"] for record in result]
        print(f"\n所有标签: {labels}")
        
        # 检查有 embedding 的节点
        result = session.run("MATCH (n) WHERE n.embedding IS NOT NULL RETURN count(n) as count")
        count = result.single()["count"]
        print(f"\n有 embedding 的节点数量: {count}")
        
        # 显示一个示例节点
        if count > 0:
            result = session.run("MATCH (n) WHERE n.embedding IS NOT NULL RETURN n LIMIT 1")
            node = result.single()["n"]
            print(f"\n示例节点标签: {list(node.labels)}")
            print(f"示例节点属性: {list(node.keys())}")
            if 'user_id' in node:
                print(f"user_id: {node['user_id']}")
    
    driver.close()
    
except Exception as e:
    print(f"❌ 错误: {e}")
