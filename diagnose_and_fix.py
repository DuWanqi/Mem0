import os
import shutil
from mem0 import Memory

print("🔍 Mem0问题诊断和修复工具")
print("=" * 60)

# 第一步：检查所有可能的向量数据存储位置
print("\n📂 第一步：检查向量数据存储位置")
print("-" * 60)

possible_locations = [
    "./mem0_test_data",
    "./mem0_clean_test", 
    "./mem0_json_test",
    "./mem0_chroma_test",
    "./mem0g_memory_data",
    "./.qdrant",
    "./qdrant_storage",
    "./chroma_db",
    "./qdrant",
    "./storage",
    "./vector_db",
    "./data"
]

found_locations = []
for location in possible_locations:
    if os.path.exists(location):
        found_locations.append(location)
        size = 0
        if os.path.isdir(location):
            for dirpath, dirnames, filenames in os.walk(location):
                for filename in filenames:
                    filepath = os.path.join(dirpath, filename)
                    try:
                        size += os.path.getsize(filepath)
                    except:
                        pass
            print(f"✅ 找到目录：{location} (大小: {size/1024:.2f} KB)")
        else:
            size = os.path.getsize(location)
            print(f"✅ 找到文件：{location} (大小: {size/1024:.2f} KB)")

if not found_locations:
    print("❌ 未找到任何向量数据存储位置")

# 第二步：检查当前目录下的所有文件和目录
print("\n📁 第二步：当前目录内容")
print("-" * 60)
try:
    all_items = os.listdir(".")
    for item in sorted(all_items):
        if item.startswith('.') or 'mem0' in item.lower() or 'qdrant' in item.lower() or 'chroma' in item.lower():
            item_path = os.path.join(".", item)
            if os.path.isdir(item_path):
                print(f"📁 {item}/")
            else:
                print(f"📄 {item}")
except Exception as e:
    print(f"❌ 检查目录失败：{e}")

# 第三步：测试嵌入模型
print("\n🧪 第三步：测试嵌入模型")
print("-" * 60)
try:
    from ollama import Client
    client = Client(host='http://localhost:11434')
    
    # 测试嵌入模型
    print("正在测试嵌入模型：nomic-embed-text:latest")
    response = client.embeddings(model='nomic-embed-text:latest', prompt='测试文本')
    embedding = response['embedding']
    print(f"✅ 嵌入模型工作正常")
    print(f"📊 向量维度：{len(embedding)}")
    print(f"📊 向量前5个值：{embedding[:5]}")
except Exception as e:
    print(f"❌ 嵌入模型测试失败：{e}")

# 第四步：检查Qdrant配置
print("\n🔧 第四步：检查Qdrant配置")
print("-" * 60)
try:
    from qdrant_client import QdrantClient
    print("✅ Qdrant客户端已安装")
    
    # 检查本地Qdrant数据
    qdrant_paths = [
        "./.qdrant",
        "./qdrant_data",
        os.path.expanduser("~/.qdrant"),
        os.path.expanduser("~/AppData/Local/Qdrant")
    ]
    
    for path in qdrant_paths:
        if os.path.exists(path):
            print(f"✅ 找到Qdrant数据：{path}")
except Exception as e:
    print(f"❌ Qdrant检查失败：{e}")

# 第五步：提供修复建议
print("\n🛠️ 第五步：修复建议")
print("-" * 60)
print("""
根据诊断结果，问题可能是：

1. **向量维度不匹配错误**：
   - 原因：Qdrant中存储了旧维度的向量数据
   - 解决：需要清理Qdrant的向量数据

2. **可能的解决方案**：

   方案A：使用新的Qdrant存储路径
   - 修改配置，使用全新的Qdrant存储路径
   - 这样可以避免与旧数据冲突

   方案B：强制重建向量索引
   - 删除所有Qdrant相关数据
   - 重新初始化Mem0

   方案C：使用不同的向量存储
   - 安装ChromaDB：pip install chromadb
   - 使用Chroma作为向量存储

3. **推荐操作**：
   - 先尝试方案A（最安全）
   - 如果失败，再尝试方案B
   - 最后考虑方案C
""")

# 第六步：尝试使用新路径初始化
print("\n🚀 第六步：尝试使用全新路径初始化")
print("-" * 60)
try:
    # 使用时间戳创建唯一路径
    import time
    timestamp = int(time.time())
    new_path = f"./mem0_fresh_{timestamp}"
    
    config = {
        "storage": {
            "type": "json",
            "path": new_path
        },
        "embedder": {
            "provider": "ollama",
            "config": {
                "model": "nomic-embed-text:latest"
            }
        },
        "llm": {
            "provider": "ollama",
            "config": {
                "model": "llama3.2:latest"
            }
        },
        # 指定新的Qdrant存储路径
        "vector_store": {
            "provider": "qdrant",
            "config": {
                "path": f"./qdrant_fresh_{timestamp}"
            }
        }
    }
    
    print(f"正在使用新路径初始化...")
    print(f"存储路径：{new_path}")
    print(f"Qdrant路径：./qdrant_fresh_{timestamp}")
    
    memory = Memory.from_config(config)
    print("✅ Mem0初始化成功！")
    
    # 测试添加记忆
    print("\n📝 测试添加记忆...")
    result = memory.add("测试记忆：这是一个测试", user_id="diagnostic")
    print(f"✅ 记忆添加成功！")
    
    # 测试搜索记忆
    print("\n🔍 测试搜索记忆...")
    results = memory.search("测试", user_id="diagnostic", limit=1)
    print(f"✅ 搜索成功！找到 {len(results)} 条结果")
    
    print("\n🎉 诊断和修复成功！")
    print(f"✅ 使用新路径解决了向量维度冲突问题")
    print(f"✅ Mem0现在可以正常工作")
    
except Exception as e:
    print(f"❌ 初始化失败：{e}")
    import traceback
    traceback.print_exc()
    
    print("\n💡 如果上述方法失败，请尝试以下步骤：")
    print("1. 完全关闭Python进程")
    print("2. 手动删除所有mem0和qdrant相关目录")
    print("3. 重新运行此脚本")
    print("4. 或者安装ChromaDB：pip install chromadb")

print("\n" + "=" * 60)
print("🏁 诊断完成")
print("=" * 60)