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

print("✅ 依赖安装完成！\n")

# ========================================
# 主程序开始
# ========================================
from mem0 import Memory
import time
import torch
import os
import json

print("🚀 Mem0个人回忆录 - Kaggle GPU版（详细调试版）")
print("=" * 60)

print("\n💡 功能说明：")
print("   ✅ 显示详细的搜索结果")
print("   ✅ 显示LLM响应内容")
print("   ✅ 显示记忆处理的完整过程")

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
    # Kaggle GPU优化配置 - 使用豆包API
    config = {
        "storage": {
            "type": "json",
            "path": "/kaggle/working/memoir_data"
        },
        "embedder": {
            "provider": "huggingface",
            "config": {
                "model": "sentence-transformers/all-MiniLM-L6-v2"
            }
        },
        "llm": {
            "provider": "openai",
            "config": {
                "model": "doubao-1-5-pro-32k-250115"
            }
        },
        "vector_store": {
            "provider": "qdrant",
            "config": {
                "collection_name": "memoir_kaggle",
                "path": "/kaggle/working/qdrant_db",
                "embedding_model_dims": 384
            }
        }
    }
    
    print("\n🔧 配置信息：")
    print(f"   嵌入模型：all-MiniLM-L6-v2")
    print(f"   嵌入设备：{device}")
    print(f"   LLM模型：豆包 doubao-1-5-pro-32k-250115")
    print(f"   API地址：https://ark.cn-beijing.volces.com/api/v3")
    print(f"   向量存储：Qdrant")
    print(f"   存储路径：/kaggle/working/")
    
    print("\n🔧 初始化Mem0...")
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
    
    # 测试添加速度
    print("\n" + "=" * 60)
    print("📝 测试添加记忆（详细版）")
    print("=" * 60)
    
    add_times = []
    for i, mem in enumerate(memories, 1):
        print(f"\n{'='*60}")
        print(f"📝 添加第 {i} 条记忆")
        print(f"{'='*60}")
        print(f"内容：{mem}")
        print(f"{'='*60}")
        
        start_time = time.time()
        result = memory.add(mem, user_id="kaggle_user")
        end_time = time.time()
        add_time = end_time - start_time
        add_times.append(add_time)
        
        print(f"⏱️ 耗时：{add_time:.3f}秒")
        
        # 显示返回结果
        if result:
            print(f"✅ 添加成功")
            if isinstance(result, dict):
                print(f"   返回类型：dict")
                print(f"   返回内容：{json.dumps(result, ensure_ascii=False, indent=2)[:200]}...")
            elif isinstance(result, list):
                print(f"   返回类型：list")
                print(f"   返回长度：{len(result)}")
                for j, item in enumerate(result):
                    print(f"   [{j+1}] {str(item)[:100]}...")
            else:
                print(f"   返回类型：{type(result)}")
                print(f"   返回内容：{str(result)[:200]}...")
        else:
            print(f"❌ 添加失败：返回None")
    
    avg_add_time = sum(add_times) / len(add_times)
    print(f"\n{'='*60}")
    print("📊 添加统计：")
    print(f"   总条数：{len(memories)}")
    print(f"   总耗时：{sum(add_times):.2f}秒")
    print(f"   平均：{avg_add_time:.3f}秒/条")
    print(f"   最快：{min(add_times):.3f}秒")
    print(f"   最慢：{max(add_times):.3f}秒")
    
    # 测试查询速度
    print("\n" + "=" * 60)
    print("🔍 测试查询记忆（详细版）")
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
        else:
            actual_results = results if results else []
            relations = None
            print(f"📊 找到 {len(actual_results)} 条相关记忆")
        
        if actual_results:
            for j, result in enumerate(actual_results, 1):
                print(f"\n{'='*60}")
                print(f"📄 结果 {j}")
                print(f"{'='*60}")
                
                # 先显示完整的数据结构
                print(f"🔍 数据类型：{type(result)}")
                print(f"🔍 完整内容：")
                print(json.dumps(result, ensure_ascii=False, indent=2))
                
                if isinstance(result, dict):
                    # 显示所有字段
                    print(f"\n📋 字段解析：")
                    for key, value in result.items():
                        if key == 'memory':
                            print(f"💭 记忆内容：{value}")
                        elif key == 'score':
                            print(f"📈 相似度：{value:.4f}")
                        elif key == 'metadata':
                            print(f"📋 元数据：{json.dumps(value, ensure_ascii=False)}")
                        else:
                            print(f"🔑 {key}：{value}")
                elif isinstance(result, str):
                    print(f"💭 记忆内容：{result}")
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
    print(f"   最快：{min(search_times):.3f}秒")
    print(f"   最慢：{max(search_times):.3f}秒")
    
    # 测试LLM响应
    print("\n" + "=" * 60)
    print("🤖 测试LLM直接调用")
    print("=" * 60)
    
    from openai import OpenAI
    
    client = OpenAI(
        api_key=ark_api_key,
        base_url="https://ark.cn-beijing.volces.com/api/v3"
    )
    
    test_prompts = [
        "请简单回复：你好",
        "1998年夏天，我在北京的小学第一次学会了骑自行车，请总结一下",
        "2010年考入清华大学计算机系，这是我人生中最自豪的时刻，请评价一下"
    ]
    
    llm_times = []
    for i, prompt in enumerate(test_prompts, 1):
        print(f"\n{'='*60}")
        print(f"🤖 LLM调用 {i}")
        print(f"{'='*60}")
        print(f"提示词：{prompt[:50]}...")
        print(f"{'='*60}")
        
        start_time = time.time()
        response = client.chat.completions.create(
            model="doubao-1-5-pro-32k-250115",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=100
        )
        end_time = time.time()
        llm_time = end_time - start_time
        llm_times.append(llm_time)
        
        print(f"⏱️ 响应耗时：{llm_time:.3f}秒")
        
        if response and response.choices:
            content = response.choices[0].message.content
            print(f"✅ LLM响应成功")
            print(f"📝 响应内容：{content}")
            print(f"📊 Token使用：{response.usage.total_tokens if hasattr(response, 'usage') else 'N/A'}")
        else:
            print(f"❌ LLM响应失败")
    
    avg_llm_time = sum(llm_times) / len(llm_times)
    print(f"\n{'='*60}")
    print("📊 LLM统计：")
    print(f"   总调用：{len(test_prompts)}次")
    print(f"   总耗时：{sum(llm_times):.3f}秒")
    print(f"   平均：{avg_llm_time:.3f}秒/次")
    print(f"   最快：{min(llm_times):.3f}秒")
    print(f"   最慢：{max(llm_times):.3f}秒")
    
    # 性能分析
    print("\n" + "=" * 60)
    print("📊 性能分析")
    print("=" * 60)
    
    print(f"""
1. 添加记忆性能：
   - 平均：{avg_add_time:.3f}秒/条
   - 总计：{sum(add_times):.2f}秒（{len(memories)}条）
   
2. 查询记忆性能：
   - 平均：{avg_search_time:.3f}秒/次
   - 总计：{sum(search_times):.3f}秒（{len(queries)}次）
   
3. LLM响应性能：
   - 平均：{avg_llm_time:.3f}秒/次
   - 总计：{sum(llm_times):.3f}秒（{len(test_prompts)}次）
   
4. 性能对比：
   - 添加速度 vs 查询速度：{avg_add_time/avg_search_time:.1f}倍
   - LLM响应 vs 添加速度：{avg_llm_time/avg_add_time:.1f}倍
""")
    
    # 瓶颈分析
    print("🔍 瓶颈分析：")
    
    if avg_llm_time > avg_add_time * 0.8:
        print("🔴 主要瓶颈：LLM响应时间")
        print("   建议：")
        print("   1. 使用更快的LLM模型")
        print("   2. 减少LLM调用的复杂度")
        print("   3. 考虑使用本地LLM")
    elif avg_add_time > 5:
        print("🟡 次要瓶颈：添加记忆速度")
        print("   建议：")
        print("   1. 检查GPU是否正常工作")
        print("   2. 检查Qdrant配置")
        print("   3. 考虑批量添加")
    elif avg_search_time > 1:
        print("🟡 次要瓶颈：查询速度")
        print("   建议：")
        print("   1. 优化向量索引")
        print("   2. 考虑使用更快的向量数据库")
    else:
        print("🟢 性能良好")
    
    # 最终总结
    print("\n" + "=" * 60)
    print("🎉 测试完成")
    print("=" * 60)
    
    print("\n📋 测试总结：")
    print(f"✅ 成功添加 {len(memories)} 条记忆")
    print(f"✅ 成功查询 {len(queries)} 次")
    print(f"✅ 成功调用 LLM {len(test_prompts)} 次")
    print(f"✅ 平均添加速度：{avg_add_time:.3f}秒/条")
    print(f"✅ 平均查询速度：{avg_search_time:.3f}秒/次")
    print(f"✅ 平均LLM响应：{avg_llm_time:.3f}秒/次")
    
    print("\n💡 优化建议：")
    print("""
1. 如果LLM是瓶颈：
   - 使用更快的模型（如doubao-lite）
   - 减少LLM调用的复杂度
   - 考虑使用本地LLM（如Ollama）

2. 如果添加速度慢：
   - 确认GPU正常工作
   - 检查网络延迟
   - 考虑批量添加

3. 如果查询速度慢：
   - 优化向量索引
   - 考虑使用更快的向量数据库
""")
    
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

print("\n" + "=" * 60)
print("🏁 测试结束")
print("=" * 60)
