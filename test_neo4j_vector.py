"""
测试 Neo4j 的向量函数支持
"""
from neo4j import GraphDatabase

print("=" * 80)
print("🔍 测试 Neo4j 向量函数支持")
print("=" * 80)

uri = "bolt://localhost:7687"
username = "neo4j"
password = "mem0password"

try:
    driver = GraphDatabase.driver(uri, auth=(username, password))
    driver.verify_connectivity()
    print("✅ 成功连接到 Neo4j 数据库\n")
    
    with driver.session() as session:
        # 测试向量相似度函数
        print("测试 1: vector.similarity.cosine 函数")
        try:
            result = session.run("RETURN vector.similarity.cosine([1.0, 2.0, 3.0], [1.0, 2.0, 3.0]) as similarity")
            similarity = result.single()["similarity"]
            print(f"✅ 函数可用，相似度: {similarity}")
        except Exception as e:
            print(f"❌ 函数不可用: {e}")
        
        # 检查 Neo4j 版本
        print("\n测试 2: Neo4j 版本")
        result = session.run("CALL dbms.components() YIELD name, versions, edition RETURN name, versions[0] as version, edition")
        record = result.single()
        print(f"  名称: {record['name']}")
        print(f"  版本: {record['version']}")
        print(f"  版本: {record['edition']}")
        
        # 检查可用的函数
        print("\n测试 3: 检查向量相关函数")
        result = session.run("SHOW FUNCTIONS YIELD name WHERE name CONTAINS 'vector' RETURN name")
        functions = [record["name"] for record in result]
        if functions:
            print(f"✅ 找到 {len(functions)} 个向量相关函数:")
            for func in functions:
                print(f"  - {func}")
        else:
            print("❌ 未找到向量相关函数")
        
        # 检查是否启用了 GDS 插件
        print("\n测试 4: 检查 GDS 插件")
        try:
            result = session.run("CALL gds.version() YIELD version RETURN version")
            version = result.single()["version"]
            print(f"✅ GDS 插件已安装，版本: {version}")
        except Exception as e:
            print(f"❌ GDS 插件未安装或不可用: {e}")
    
    driver.close()
    
except Exception as e:
    print(f"❌ 连接失败: {e}")
