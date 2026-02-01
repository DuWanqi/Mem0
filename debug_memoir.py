from mem0 import Memory
import json
import os

print("🔍 调试回忆录数据存储")
print("=" * 60)

# 初始化Mem0
config = {
    "storage": {
        "type": "json",
        "path": "./memoir_data"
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
    "vector_store": {
        "provider": "qdrant",
        "config": {
            "collection_name": "memoir_collection",
            "path": "./qdrant_memoir",
            "embedding_model_dims": 768
        }
    }
}

print("\n🔧 初始化Mem0...")
memory = Memory.from_config(config)
print("✅ Mem0初始化成功")

# 检查JSON存储文件
print("\n📂 检查JSON存储文件...")
json_path = "./memoir_data"
if os.path.exists(json_path):
    print(f"✅ 找到存储目录：{json_path}")
    for root, dirs, files in os.walk(json_path):
        for file in files:
            file_path = os.path.join(root, file)
            print(f"   📄 {file}")
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    print(f"      数据类型：{type(data)}")
                    print(f"      数据内容：{str(data)[:200]}...")
            except Exception as e:
                print(f"      ❌ 读取失败：{e}")
else:
    print(f"❌ 未找到存储目录：{json_path}")

# 测试添加一条记忆
print("\n📝 测试添加记忆...")
test_memory = "这是一条测试记忆：2024年1月1日，我开始使用Mem0记录回忆"
try:
    result = memory.add(test_memory, user_id="debug_user")
    print(f"✅ 添加成功")
    print(f"   返回结果类型：{type(result)}")
    print(f"   返回结果：{result}")
except Exception as e:
    print(f"❌ 添加失败：{e}")
    import traceback
    traceback.print_exc()

# 测试获取记忆
print("\n📚 测试获取记忆...")
try:
    all_memories = memory.get_all(user_id="debug_user")
    print(f"✅ 获取成功")
    print(f"   结果类型：{type(all_memories)}")
    print(f"   结果长度：{len(all_memories) if isinstance(all_memories, list) else 'N/A'}")
    print(f"   结果内容：{all_memories}")
    
    if isinstance(all_memories, list) and len(all_memories) > 0:
        first_memory = all_memories[0]
        print(f"\n   第一条记忆类型：{type(first_memory)}")
        print(f"   第一条记忆内容：{first_memory}")
        
        if isinstance(first_memory, dict):
            print(f"\n   字典键：{first_memory.keys()}")
            for key, value in first_memory.items():
                print(f"      {key}: {value}")
except Exception as e:
    print(f"❌ 获取失败：{e}")
    import traceback
    traceback.print_exc()

# 测试搜索记忆
print("\n🔍 测试搜索记忆...")
try:
    results = memory.search("测试记忆", user_id="debug_user", limit=1)
    print(f"✅ 搜索成功")
    print(f"   结果类型：{type(results)}")
    print(f"   结果：{results}")
    
    if isinstance(results, list) and len(results) > 0:
        first_result = results[0]
        print(f"\n   第一条结果类型：{type(first_result)}")
        print(f"   第一条结果内容：{first_result}")
except Exception as e:
    print(f"❌ 搜索失败：{e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 60)
print("🏁 调试完成")
print("=" * 60)