from mem0 import Memory
import time

print("🚀 经典组合测试：all-MiniLM-L6-v2 + llama3.2 + Qdrant")
print("=" * 60)

try:
    # 你要的经典组合
    config = {
        "storage": {
            "type": "json",
            "path": "./memoir_data"
        },
        "embedder": {
            "provider": "huggingface",
            "config": {
                "model": "sentence-transformers/all-MiniLM-L6-v2"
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
                "path": "./qdrant_db",
                "embedding_model_dims": 384
            }
        }
    }
    
    print("\n🔧 初始化...")
    start_time = time.time()
    memory = Memory.from_config(config)
    end_time = time.time()
    print(f"✅ 初始化成功！耗时：{end_time - start_time:.2f}秒")
    
    # 测试添加回忆
    print("\n📝 测试添加回忆...")
    memories = [
        "1998年夏天，我在北京的小学第一次学会了骑自行车",
        "2000年春节，全家去三亚旅游，我第一次看到了大海",
        "2010年考入清华大学计算机系，这是我人生中最自豪的时刻",
        "2012年参加ACM程序设计竞赛，获得了全国一等奖",
        "2014年大三那年，我在图书馆遇到了现在的妻子",
        "2016年大学毕业，我们全班同学一起去西藏毕业旅行",
        "2017年加入一家互联网公司，成为一名软件工程师",
        "2019年负责的第一个大型项目上线，服务了超过百万用户",
        "2021年升职为技术主管，开始带领10人的团队",
        "2023年结婚，婚礼在老家举行，来了200多位亲朋好友"
    ]
    
    start_time = time.time()
    for i, mem in enumerate(memories, 1):
        result = memory.add(mem, user_id="memoir_user")
        print(f"  {i}. ✅ {mem[:30]}...")
    end_time = time.time()
    
    print(f"\n📊 添加完成：{len(memories)}条，耗时：{end_time - start_time:.2f}秒")
    print(f"   平均：{(end_time - start_time)/len(memories):.2f}秒/条")
    
    # 测试查询
    print("\n🔍 测试查询...")
    queries = [
        "我什么时候学会骑自行车的？",
        "我在大学参加过什么比赛？",
        "我什么时候结婚的？"
    ]
    
    for query in queries:
        start_time = time.time()
        results = memory.search(query, user_id="memoir_user", limit=2)
        end_time = time.time()
        print(f"\n🤔 {query}")
        print(f"⏱️ {end_time - start_time:.3f}秒")
        if results:
            for result in results:
                if isinstance(result, dict):
                    print(f"💭 {result.get('memory', 'N/A')}")
    
    print("\n🎉 测试完成！")
    print("✅ 组合：all-MiniLM-L6-v2 + llama3.2 + Qdrant")
    print("✅ 功能正常")
    
except Exception as e:
    print(f"\n❌ 失败：{e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 60)
print("🏁 结束")
print("=" * 60)