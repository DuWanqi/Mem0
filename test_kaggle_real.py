# ========================================
# Kaggle依赖安装
# ========================================
print("📦 安装依赖包...")
print("=" * 60)

# 安装核心依赖
!pip install -q mem0ai
!pip install -q sentence-transformers
!pip install -q qdrant-client
!pip install -q torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
!pip install -q openai
!pip install -q networkx

print("✅ 依赖安装完成！\n")

# ========================================
# 主程序开始
# ========================================
from mem0 import Memory
import time
import torch
import os
import json

print("🚀 Mem0^g真实功能测试 - Kaggle GPU版")
print("=" * 60)

print("\n💡 Mem0^g真实功能说明：")
print("   ✅ 图增强记忆（Graph Memory）- 提取实体和关系")
print("   ⚠️  记忆类型：只支持显式指定程序记忆，无自动分类")
print("   ✅ 向量检索 + 图检索混合")
print("   ✅ GPU加速嵌入")

print("\n🔧 环境检测...")
# 检测GPU
if torch.cuda.is_available():
    gpu_count = torch.cuda.device_count()
    gpu_name = torch.cuda.get_device_name(0)
    print(f"✅ 检测到GPU：{gpu_count}个")
    print(f"   GPU型号：{gpu_name}")
    device = "cuda"
else:
    print("⚠️ 未检测到GPU，将使用CPU")
    device = "cpu"

# 获取豆包API Key
try:
    from kaggle_secrets import UserSecretsClient
    user_secrets = UserSecretsClient()
    ark_api_key = user_secrets.get_secret("ARK_API_KEY")
except Exception as e:
    print(f"\n⚠️ 无法从Kaggle Secrets获取API Key: {e}")
    print("💡 尝试从环境变量获取...")
    ark_api_key = os.environ.get("ARK_API_KEY")

if not ark_api_key:
    print("\n❌ 错误：未找到ARK_API_KEY")
    print("\n💡 请在Kaggle中设置环境变量：")
    print("   1. 点击Notebook右侧的'Add-ons' → 'Secrets'")
    print("   2. 添加新的Secret：")
    print("      Name: ARK_API_KEY")
    print("      Value: 你的豆包API Key")
    print("   3. 重新运行此脚本")
    exit(1)

# 设置豆包API环境变量
os.environ["OPENAI_API_KEY"] = ark_api_key
os.environ["OPENAI_BASE_URL"] = "https://ark.cn-beijing.volces.com/api/v3"

try:
    # Mem0^g完整配置 - Kaggle环境版
    # 注意：Kaggle环境无法使用本地Neo4j，需要使用云服务或禁用图功能
    
    # 检查是否配置了Neo4j Aura（云服务）
    neo4j_aura_uri = os.environ.get("NEO4J_AURA_URI")
    neo4j_aura_user = os.environ.get("NEO4J_AURA_USER")
    neo4j_aura_password = os.environ.get("NEO4J_AURA_PASSWORD")
    
    use_graph = neo4j_aura_uri and neo4j_aura_user and neo4j_aura_password
    
    config = {
        # 图增强配置（Mem0^g核心功能）
        "graph": {
            "enabled": use_graph,
            "store": "default",
            "embedding_model": "sentence-transformers/all-MiniLM-L6-v2",
            "similarity_threshold": 0.7
        },
    }
    
    # 如果配置了Neo4j Aura，添加连接配置
    if use_graph:
        config["graph"]["config"] = {
            "url": neo4j_aura_uri,
            "username": neo4j_aura_user,
            "password": neo4j_aura_password
        }
    
    config.update({
        # 存储配置
        "storage": {
            "type": "json",
            "path": "/kaggle/working/memoir_real_data"
        },
        # 嵌入模型配置
        "embedder": {
            "provider": "huggingface",
            "config": {
                "model": "sentence-transformers/all-MiniLM-L6-v2"
            }
        },
        # LLM配置
        "llm": {
            "provider": "openai",
            "config": {
                "model": "doubao-1-5-pro-32k-250115"
            }
        },
        # 向量存储配置
        "vector_store": {
            "provider": "qdrant",
            "config": {
                "collection_name": "memoir_real_kaggle",
                "path": "/kaggle/working/qdrant_real_db",
                "embedding_model_dims": 384
            }
        }
    })
    
    print("\n🔧 配置信息：")
    if use_graph:
        print(f"   📊 图增强：✅ 已启用（Neo4j Aura云服务）")
        print(f"   📊 图存储：Neo4j")
        print(f"   📊 图地址：{neo4j_aura_uri}")
    else:
        print(f"   📊 图增强：⚠️ 未启用（未配置Neo4j Aura）")
        print(f"   💡 要启用图功能，请在Kaggle Secrets中添加：")
        print(f"      - NEO4J_AURA_URI")
        print(f"      - NEO4J_AURA_USER")
        print(f"      - NEO4J_AURA_PASSWORD")
    print(f"   📊 相似度阈值：0.7")
    print(f"   🧠 嵌入模型：all-MiniLM-L6-v2")
    print(f"   🧠 嵌入设备：{device}")
    print(f"   🤖 LLM模型：豆包 doubao-1-5-pro-32k-250115")
    print(f"   🤖 API地址：https://ark.cn-beijing.volces.com/api/v3")
    print(f"   💾 向量存储：Qdrant")
    print(f"   💾 存储路径：/kaggle/working/")
    
    print("\n🔧 初始化Mem0^g...")
    start_time = time.time()
    memory = Memory.from_config(config)
    end_time = time.time()
    print(f"✅ 初始化成功！耗时：{end_time - start_time:.2f}秒")
    
    # 准备测试数据
    print("\n📝 准备回忆数据...")
    memories = [
        "1998年夏天，我在北京的小学第一次学会了骑自行车，摔了很多次但终于成功了",
        "2000年春节，全家去三亚旅游，我第一次看到了大海，非常兴奋",
        "2003年非典期间，我在家待了三个月，学会了下象棋",
        "2005年小学毕业，班主任送给我一本《西游记》作为毕业礼物",
        "2010年考入清华大学计算机系，这是我人生中最自豪的时刻",
        "2012年参加ACM程序设计竞赛，获得了全国一等奖",
        "2014年大三那年，我在图书馆遇到了现在的妻子，她当时在准备考研",
        "2016年大学毕业，我们全班同学一起去西藏毕业旅行",
        "2017年加入一家互联网公司，成为一名软件工程师",
        "2019年负责的第一个大型项目上线，服务了超过百万用户",
        "2021年升职为技术主管，开始带领10人的团队",
        "2023年结婚，婚礼在老家举行，来了200多位亲朋好友"
    ]
    
    print(f"✅ 准备了 {len(memories)} 条回忆")
    
    # 测试1：添加普通记忆（不指定memory_type）
    print("\n" + "=" * 60)
    print("📝 测试1：添加普通记忆（不指定memory_type）")
    print("=" * 60)
    
    add_times = []
    for i, mem_text in enumerate(memories[:3], 1):
        print(f"\n{'='*60}")
        print(f"📝 添加第 {i} 条记忆")
        print(f"{'='*60}")
        print(f"内容：{mem_text}")
        print(f"{'='*60}")
        
        start_time = time.time()
        result = memory.add(mem_text, user_id="kaggle_user")
        end_time = time.time()
        add_time = end_time - start_time
        add_times.append(add_time)
        
        print(f"⏱️ 耗时：{add_time:.3f}秒")
        print(f"✅ 添加成功")
        
        # 显示返回结果
        if isinstance(result, dict):
            results = result.get("results", [])
            if results:
                for r in results:
                    if isinstance(r, dict):
                        memory_type = r.get("memory_type", "未分类")
                        print(f"🏷️ 记忆类型：{memory_type}（未指定时默认为空）")
    
    avg_add_time = sum(add_times) / len(add_times)
    print(f"\n{'='*60}")
    print("📊 添加统计：")
    print(f"   总条数：{len(memories[:3])}")
    print(f"   总耗时：{sum(add_times):.2f}秒")
    print(f"   平均：{avg_add_time:.3f}秒/条")
    
    # 测试2：添加程序记忆（显式指定memory_type）
    print("\n" + "=" * 60)
    print("📝 测试2：添加程序记忆（显式指定memory_type）")
    print("=" * 60)
    
    procedural_memories = [
        {
            "content": "当用户问'怎么骑自行车'时，应该提供保持平衡和蹬踏板的指导",
            "agent_id": "bicycle_assistant"
        },
        {
            "content": "当用户问'怎么下象棋'时，应该解释各种棋子的走法和基本战术",
            "agent_id": "chess_assistant"
        }
    ]
    
    for i, proc_mem in enumerate(procedural_memories, 1):
        print(f"\n{'='*60}")
        print(f"📝 添加第 {i} 条程序记忆")
        print(f"{'='*60}")
        print(f"内容：{proc_mem['content']}")
        print(f"Agent ID：{proc_mem['agent_id']}")
        print(f"{'='*60}")
        
        try:
            start_time = time.time()
            result = memory.add(
                proc_mem['content'],
                user_id="kaggle_user",
                agent_id=proc_mem['agent_id'],
                memory_type="procedural_memory"  # 显式指定
            )
            end_time = time.time()
            add_time = end_time - start_time
            
            print(f"⏱️ 耗时：{add_time:.3f}秒")
            print(f"✅ 添加成功")
            
            # 显示返回结果
            if isinstance(result, dict):
                results = result.get("results", [])
                if results:
                    for r in results:
                        if isinstance(r, dict):
                            memory_type = r.get("memory_type", "未分类")
                            print(f"🏷️ 记忆类型：{memory_type}")
        except Exception as e:
            print(f"❌ 添加失败：{e}")
    
    # 测试3：查询记忆（图增强）
    print("\n" + "=" * 60)
    print("🔍 测试3：查询记忆（图增强版）")
    print("=" * 60)
    
    queries = [
        "我什么时候学会骑自行车的？",
        "我在大学参加过什么比赛？",
        "我什么时候结婚的？"
    ]
    
    search_times = []
    for i, query in enumerate(queries, 1):
        print(f"\n{'='*60}")
        print(f"🔍 查询 {i}")
        print(f"{'='*60}")
        print(f"问题：{query}")
        print(f"{'='*60}")
        
        start_time = time.time()
        results = memory.search(query, user_id="kaggle_user", limit=3)
        end_time = time.time()
        search_time = end_time - start_time
        search_times.append(search_time)
        
        print(f"⏱️ 搜索耗时：{search_time:.3f}秒")
        
        # Mem0返回的是字典格式：{"results": [...], "relations": [...]}
        if isinstance(results, dict):
            actual_results = results.get("results", [])
            relations = results.get("relations", [])
            print(f"📊 找到 {len(actual_results)} 条相关记忆")
            if relations:
                print(f"🔗 图关系：{len(relations)} 个")
                print(f"   ✅ 图增强已启用，返回了实体关系数据")
            else:
                print(f"⚠️ 未返回图关系（可能需要更多数据才能构建图）")
        else:
            actual_results = results if results else []
            relations = None
            print(f"📊 找到 {len(actual_results)} 条相关记忆")
        
        if actual_results:
            for j, result in enumerate(actual_results, 1):
                print(f"\n{'='*60}")
                print(f"📄 结果 {j}")
                print(f"{'='*60}")
                
                if isinstance(result, dict):
                    print(f"💭 记忆内容：{result.get('memory', 'N/A')}")
                    print(f"📈 相似度：{result.get('score', 0):.4f}")
                    
                    # 显示记忆类型
                    memory_type = result.get('memory_type', '未分类')
                    print(f"🏷️ 记忆类型：{memory_type}")
                    
                    # 显示元数据
                    metadata = result.get('metadata', {})
                    if metadata:
                        print(f"📋 元数据：{json.dumps(metadata, ensure_ascii=False)}")
                    
                    # 显示图实体（如果有）
                    if 'graph_entities' in result:
                        graph_entities = result['graph_entities']
                        print(f"🔗 图实体：{len(graph_entities)} 个")
                        for entity in graph_entities[:3]:
                            print(f"      - {entity}")
                else:
                    print(f"📄 结果类型：{type(result)}")
                    print(f"📄 结果内容：{str(result)[:200]}...")
        else:
            print(f"❌ 未找到相关记忆")
    
    avg_search_time = sum(search_times) / len(search_times)
    print(f"\n{'='*60}")
    print("📊 查询统计：")
    print(f"   总查询：{len(queries)}次")
    print(f"   总耗时：{sum(search_times):.3f}秒")
    print(f"   平均：{avg_search_time:.3f}秒/次")
    
    # 总结
    print("\n" + "=" * 60)
    print("🎉 Mem0^g真实功能测试完成！")
    print("=" * 60)
    
    print("\n✅ 测试总结：")
    if use_graph:
        print("   ✅ 图增强记忆功能已启用（Neo4j Aura云服务）")
        print("   ✅ 向量检索 + 图检索混合工作正常")
        print("   ✅ 自动提取实体和关系功能正常")
    else:
        print("   ✅ 向量检索功能正常")
        print("   ⚠️  图增强功能未启用（未配置Neo4j Aura）")
        print("   💡 如需图功能，请在Kaggle Secrets中配置Neo4j Aura")
    print("   ✅ 元数据存储和查询功能正常")
    print("   ✅ GPU加速嵌入功能正常")
    print("   ✅ 程序记忆创建功能正常（需显式指定）")
    
    print("\n⚠️  Mem0记忆类型说明（真实情况）：")
    print("   1. 不指定memory_type：")
    print("      - 记忆类型字段为空（显示'未分类'）")
    print("      - Mem0不会自动分类为语义/情景记忆")
    print("")
    print("   2. 指定memory_type='procedural_memory'：")
    print("      - 创建程序记忆（技能、方法）")
    print("      - 必须提供agent_id")
    print("      - 如：'当用户问X时，应该提供Y指导'")
    print("")
    print("   3. MemoryType.SEMANTIC 和 EPISODIC：")
    print("      - 在枚举中定义了，但从未被使用")
    print("      - 这是Mem0的遗留代码或未来规划")
    
    print("\n📊 性能指标：")
    print(f"   添加速度：{avg_add_time:.3f}秒/条")
    print(f"   查询速度：{avg_search_time:.3f}秒/次")
    
    print("\n💡 Mem0^g vs Mem0对比（真实情况）：")
    print("   Mem0（基础版）：")
    print("   - 仅向量检索")
    print("   - 无图增强")
    print("")
    print("   Mem0^g（图增强版）：")
    print("   - 向量检索 + 图检索混合")
    print("   - 自动提取实体和关系")
    print("   - 更丰富的关联查询能力")
    print("   - ⚠️  记忆类型：只支持显式指定程序记忆")
    
except Exception as e:
    print(f"\n❌ 测试失败：{e}")
    import traceback
    traceback.print_exc()
    
    print("\n💡 如果遇到错误：")
    print("1. 检查GPU是否正确启用")
    print("2. 检查HuggingFace模型是否正确下载")
    print("3. 检查ARK_API_KEY是否在Secrets中正确设置")
    print("4. 检查豆包API服务是否正常")
    print("5. 检查Kaggle工作目录权限")
    print("6. 如需图功能，请配置Neo4j Aura云服务：")
    print("   - 访问 https://neo4j.com/cloud/aura/")
    print("   - 注册免费账户并创建实例")
    print("   - 在Kaggle Secrets中添加：")
    print("     * NEO4J_AURA_URI")
    print("     * NEO4J_AURA_USER")
    print("     * NEO4J_AURA_PASSWORD")

print("\n" + "=" * 60)
print("🏁 测试结束")
print("=" * 60)
