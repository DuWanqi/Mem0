"""
清空 Neo4j 数据库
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
        # 删除所有节点和关系
        result = session.run("MATCH (n) DETACH DELETE n")
        summary = result.consume()
        print(f"✅ 已删除 {summary.counters.nodes_deleted} 个节点")
        print(f"✅ 已删除 {summary.counters.relationships_deleted} 个关系")
    
    driver.close()
    print("\n✅ 数据库已清空")
    
except Exception as e:
    print(f"❌ 错误: {e}")
