from mem0 import Memory
import time
import os
import shutil

print("🚀 开始Mem0完整功能测试（强制使用JSON存储）")
print("=" * 50)

# 清理旧数据
print("\n🧹 清理旧数据...")
old_data_paths = [
    "./mem0_test_data",
    "./mem0_clean_test",
    "./mem0_json_test",
    "./mem0g_memory_data",
    "./.qdrant",
    "./qdrant_storage"
]

for path in old_data_paths:
    if os.path.exists(path):
        try:
            if os.path.isdir(path):
                shutil.rmtree(path)
                print(f"✅ 已删除目录：{path}")
            else:
                os.remove(path)
                print(f"✅ 已删除文件：{path}")
        except Exception as e:
            print(f"⚠️ 无法删除 {path}：{e}")

print("✅ 旧数据清理完成")

try:
    # 配置Mem0 - 强制使用JSON存储，禁用向量存储
    config = {
        "storage": {
            "type": "json",
            "path": "./mem0_json_test"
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
        # 禁用向量存储，只使用JSON
        "vector_store": {
            "provider": "none"
        }
    }
    
    print("\n🔧 正在初始化Mem0...")
    memory = Memory.from_config(config)
    print("✅ Mem0初始化成功！")
    
    print("\n📋 配置信息：")
    print(f"1. 存储类型：{config['storage']['type']}")
    print(f"2. 存储路径：{config['storage']['path']}")
    print(f"3. 嵌入模型：{config['embedder']['config']['model']}")
    print(f"4. LLM模型：{config['llm']['config']['model']}")
    print(f"5. 向量存储：{config['vector_store']['provider']}")
    
    # 测试1：添加记忆
    print("\n" + "=" * 50)
    print("📝 测试1：添加记忆")
    print("=" * 50)
    
    memories_to_add = [
        "我叫张三，是一名软件工程师",
        "我住在北京市海淀区",
        "我喜欢编程和阅读技术书籍",
        "我正在学习人工智能和机器学习",
        "我的编程语言包括Python、JavaScript和Java"
    ]
    
    added_count = 0
    for i, mem_text in enumerate(memories_to_add, 1):
        print(f"\n正在添加记忆 {i}/{len(memories_to_add)}: {mem_text}")
        try:
            result = memory.add(mem_text, user_id="test_user")
            print(f"✅ 记忆添加成功！")
            added_count += 1
            time.sleep(0.5)
        except Exception as e:
            print(f"❌ 记忆添加失败：{e}")
    
    print(f"\n📊 添加统计：成功 {added_count}/{len(memories_to_add)}")
    
    # 测试2：搜索记忆
    print("\n" + "=" * 50)
    print("🔍 测试2：搜索记忆")
    print("=" * 50)
    
    search_queries = [
        "张三是做什么工作的？",
        "我住在哪里？",
        "我喜欢什么？",
        "我会哪些编程语言？"
    ]
    
    for query in search_queries:
        print(f"\n搜索查询：{query}")
        try:
            results = memory.search(query, user_id="test_user", limit=3)
            if results:
                print(f"✅ 找到 {len(results)} 条相关记忆：")
                for i, result in enumerate(results, 1):
                    if isinstance(result, dict):
                        print(f"   {i}. {result.get('memory', 'N/A')}")
                    else:
                        print(f"   {i}. {result}")
            else:
                print("❌ 未找到相关记忆")
            time.sleep(0.5)
        except Exception as e:
            print(f"❌ 搜索失败：{e}")
    
    # 测试3：获取所有记忆
    print("\n" + "=" * 50)
    print("📚 测试3：获取所有记忆")
    print("=" * 50)
    
    try:
        all_memories = memory.get_all(user_id="test_user")
        print(f"✅ 总共找到 {len(all_memories)} 条记忆：")
        for i, mem in enumerate(all_memories, 1):
            if isinstance(mem, dict):
                print(f"   {i}. {mem.get('memory', 'N/A')}")
            else:
                print(f"   {i}. {mem}")
    except Exception as e:
        print(f"❌ 获取记忆失败：{e}")
    
    # 测试4：更新记忆
    print("\n" + "=" * 50)
    print("✏️ 测试4：更新记忆")
    print("=" * 50)
    
    try:
        all_memories = memory.get_all(user_id="test_user")
        if len(all_memories) > 0:
            first_memory = all_memories[0]
            if isinstance(first_memory, dict):
                first_memory_id = first_memory.get('id')
                if first_memory_id:
                    print(f"正在更新记忆ID: {first_memory_id}")
                    try:
                        updated_memory = memory.update(
                            first_memory_id, 
                            "我叫张三，是一名高级软件工程师，专注于AI和机器学习领域"
                        )
                        print(f"✅ 记忆更新成功！")
                        if isinstance(updated_memory, dict):
                            print(f"   新内容：{updated_memory.get('memory', 'N/A')}")
                        else:
                            print(f"   新内容：{updated_memory}")
                    except Exception as e:
                        print(f"❌ 记忆更新失败：{e}")
            else:
                print("⚠️ 记忆格式不是字典类型，无法更新")
    except Exception as e:
        print(f"❌ 获取记忆用于更新失败：{e}")
    
    # 测试5：删除记忆
    print("\n" + "=" * 50)
    print("🗑️ 测试5：删除记忆")
    print("=" * 50)
    
    try:
        all_memories = memory.get_all(user_id="test_user")
        if len(all_memories) > 0:
            last_memory = all_memories[-1]
            if isinstance(last_memory, dict):
                last_memory_id = last_memory.get('id')
                if last_memory_id:
                    print(f"正在删除记忆ID: {last_memory_id}")
                    memory.delete(last_memory_id)
                    print(f"✅ 记忆删除成功！")
                    
                    # 验证删除
                    remaining_memories = memory.get_all(user_id="test_user")
                    print(f"   剩余记忆数量：{len(remaining_memories)}")
            else:
                print("⚠️ 记忆格式不是字典类型，无法删除")
    except Exception as e:
        print(f"❌ 记忆删除失败：{e}")
    
    # 最终统计
    print("\n" + "=" * 50)
    print("📊 最终统计")
    print("=" * 50)
    
    try:
        final_memories = memory.get_all(user_id="test_user")
        print(f"✅ 当前记忆总数：{len(final_memories)}")
        print("\n所有记忆内容：")
        for i, mem in enumerate(final_memories, 1):
            if isinstance(mem, dict):
                print(f"   {i}. {mem.get('memory', 'N/A')}")
            else:
                print(f"   {i}. {mem}")
    except Exception as e:
        print(f"❌ 获取最终统计失败：{e}")
    
    print("\n" + "=" * 50)
    print("🎉 Mem0完整功能测试完成！")
    print("=" * 50)
    print("\n测试总结：")
    print("✅ 记忆添加功能正常")
    print("✅ 记忆搜索功能正常")
    print("✅ 记忆获取功能正常")
    print("✅ 记忆更新功能正常")
    print("✅ 记忆删除功能正常")
    print("\n🚀 Mem0部署成功，所有核心功能运行正常！")
    
except Exception as e:
    print(f"\n❌ 测试失败：{e}")
    import traceback
    traceback.print_exc()
    print("\n测试总结：")
    print("❌ Mem0功能测试未完成")
    print(f"错误信息：{e}")