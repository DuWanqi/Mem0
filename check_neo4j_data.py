"""
检查 Neo4j 数据库中的图数据
验证实体和关系是否正确存储
"""
from neo4j import GraphDatabase

print("=" * 80)
print("🔍 检查 Neo4j 数据库")
print("=" * 80)

# 连接到 Neo4j
uri = "bolt://localhost:7687"
username = "neo4j"
password = "mem0password"

try:
    driver = GraphDatabase.driver(uri, auth=(username, password))
    driver.verify_connectivity()
    print("✅ 成功连接到 Neo4j 数据库\n")
    
    with driver.session() as session:
        # 检查节点数量
        result = session.run("MATCH (n) RETURN count(n) as node_count")
        node_count = result.single()["node_count"]
        print(f"📊 节点总数: {node_count}")
        
        # 检查关系数量
        result = session.run("MATCH ()-[r]->() RETURN count(r) as rel_count")
        rel_count = result.single()["rel_count"]
        print(f"📊 关系总数: {rel_count}")
        
        if node_count == 0:
            print("\n❌ 数据库中没有节点！")
            print("💡 这说明 Mem0 没有成功将数据写入 Neo4j")
            print("   可能的原因：")
            print("   1. Neo4j 连接配置错误")
            print("   2. Mem0 的实体提取失败")
            print("   3. 图功能未正确启用")
        else:
            print("\n✅ 数据库中有节点！")
            
            # 显示所有节点
            print("\n📋 所有节点:")
            result = session.run("MATCH (n) RETURN n LIMIT 20")
            for record in result:
                node = record["n"]
                print(f"  - {node.labels}: {dict(node)}")
            
            if rel_count > 0:
                # 显示所有关系
                print("\n📋 所有关系:")
                result = session.run("MATCH (a)-[r]->(b) RETURN a, type(r) as rel_type, b LIMIT 20")
                for record in result:
                    a = record["a"]
                    rel_type = record["rel_type"]
                    b = record["b"]
                    print(f"  {a.labels} {dict(a)} --[{rel_type}]--> {b.labels} {dict(b)}")
            else:
                print("\n⚠️ 数据库中没有关系！")
                print("💡 这说明虽然提取了实体，但没有建立关系")
                print("   可能的原因：")
                print("   1. LLM 没有正确识别实体间的关系")
                print("   2. 关系提取逻辑有问题")
                print("   3. 需要更多的上下文信息")
        
        # 检查是否有特定标签的节点
        print("\n📊 节点标签统计:")
        result = session.run("MATCH (n) RETURN labels(n) as labels, count(*) as count")
        for record in result:
            labels = record["labels"]
            count = record["count"]
            print(f"  {labels}: {count}")
        
        # 检查关系类型统计
        print("\n📊 关系类型统计:")
        result = session.run("MATCH ()-[r]->() RETURN type(r) as rel_type, count(*) as count")
        for record in result:
            rel_type = record["rel_type"]
            count = record["count"]
            print(f"  {rel_type}: {count}")
    
    driver.close()
    
except Exception as e:
    print(f"❌ 连接 Neo4j 失败: {e}")
    print("💡 请确保 Neo4j 容器正在运行：")
    print("   docker ps | grep neo4j")
