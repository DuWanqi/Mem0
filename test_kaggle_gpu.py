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

print("🚀 Mem0个人回忆录 - Kaggle GPU版（豆包API）")
print("=" * 60)

print("\n💡 Kaggle环境优势：")
print("   ✅ 免费GPU加速")
print("   ✅ HuggingFace嵌入速度提升10-100倍")
print("   ✅ 使用豆包API，无需OpenAI Key")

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
    print("\n📝 测试添加速度（GPU加速）...")
    start_time = time.time()
    
    for i, mem in enumerate(memories, 1):
        result = memory.add(mem, user_id="kaggle_user")
        print(f"  {i}. ✅ {mem[:30]}...")
    
    end_time = time.time()
    elapsed_time = end_time - start_time
    
    print(f"\n📊 添加完成：")
    print(f"   成功：{len(memories)}条")
    print(f"   总耗时：{elapsed_time:.2f}秒")
    print(f"   平均：{elapsed_time/len(memories):.3f}秒/条")
    
    # 性能对比
    print("\n📈 性能对比：")
    print(f"""
   本地CPU（Ollama）：~117秒/条
   本地CPU（HuggingFace）：~135秒/条
   Kaggle GPU（HuggingFace）：{elapsed_time/len(memories):.3f}秒/条
   
🚀 GPU加速：{117/(elapsed_time/len(memories)):.1f}倍
""")
    
    # 测试查询速度
    print("\n🔍 测试查询速度...")
    queries = [
        "我什么时候学会骑自行车的？",
        "我在大学参加过什么比赛？",
        "我什么时候结婚的？"
    ]
    
    total_search_time = 0
    for query in queries:
        start_time = time.time()
        results = memory.search(query, user_id="kaggle_user", limit=2)
        end_time = time.time()
        search_time = end_time - start_time
        total_search_time += search_time
        
        print(f"\n🤔 {query}")
        print(f"⏱️ {search_time:.3f}秒")
        if results:
            for result in results:
                if isinstance(result, dict):
                    print(f"💭 {result.get('memory', 'N/A')}")
    
    print(f"\n📊 查询平均：{total_search_time/len(queries):.3f}秒/次")
    
    # Kaggle特有功能
    print("\n" + "=" * 60)
    print("📁 Kaggle数据持久化")
    print("=" * 60)
    
    print("""
💡 Kaggle环境注意事项：

1. 数据存储：
   - 工作目录：/kaggle/working/
   - 临时数据：session结束后会清空
   - 需要定期下载保存

2. 持久化建议：
   - 定期导出JSON数据
   - 使用Kaggle Datasets保存
   - 下载重要数据到本地

3. GPU使用：
   - 免费T4 GPU（16GB显存）
   - 每周30小时GPU时间
   - 适合批量处理数据

4. 豆包API配置：
   - 使用火山引擎ARK API
   - 在Kaggle Secrets中设置ARK_API_KEY
   - 模型：doubao-1-5-pro-32k-250115
""")
    
    # 创建导出脚本
    print("\n💾 创建数据导出脚本...")
    
    export_script = '''
import json
import os
from mem0 import Memory

# 设置豆包API环境变量
ark_api_key = os.environ.get("ARK_API_KEY")
os.environ["OPENAI_API_KEY"] = ark_api_key
os.environ["OPENAI_BASE_URL"] = "https://ark.cn-beijing.volces.com/api/v3"

# 导出所有回忆
config = {
    "storage": {"type": "json", "path": "/kaggle/working/memoir_data"},
    "embedder": {"provider": "huggingface", "config": {"model": "sentence-transformers/all-MiniLM-L6-v2"}},
    "llm": {
        "provider": "openai",
        "config": {
            "model": "doubao-1-5-pro-32k-250115"
        }
    },
    "vector_store": {"provider": "qdrant", "config": {"collection_name": "memoir_kaggle", "path": "/kaggle/working/qdrant_db", "embedding_model_dims": 384}}
}

memory = Memory.from_config(config)
all_memories = memory.get_all(user_id="kaggle_user")

# 保存到JSON文件
with open("/kaggle/working/memoir_export.json", "w", encoding="utf-8") as f:
    json.dump(all_memories, f, ensure_ascii=False, indent=2)

print(f"✅ 已导出 {len(all_memories)} 条回忆到 memoir_export.json")
'''
    
    with open("/kaggle/working/export_memoir.py", "w", encoding="utf-8") as f:
        f.write(export_script)
    
    print("✅ 已创建导出脚本：export_memoir.py")
    print("💡 运行 'python export_memoir.py' 导出数据")
    
    # 最终总结
    print("\n" + "=" * 60)
    print("🎉 Kaggle GPU测试完成")
    print("=" * 60)
    
    print("\n📊 测试总结：")
    print(f"✅ 成功记录 {len(memories)} 条回忆")
    print(f"✅ 添加速度：{elapsed_time/len(memories):.3f}秒/条")
    print(f"✅ 查询速度：{total_search_time/len(queries):.3f}秒/次")
    
    if elapsed_time/len(memories) < 1:
        print("🚀 GPU加速效果：优秀")
    elif elapsed_time/len(memories) < 5:
        print("✅ GPU加速效果：良好")
    else:
        print("⚠️ GPU加速效果：一般")
    
    print("\n💡 Kaggle使用建议：")
    print("""
1. 上传此脚本到Kaggle Notebook
2. 确保GPU已启用（Settings → Accelerator → GPU T4）
3. 在Secrets中设置ARK_API_KEY
4. 运行脚本测试性能
5. 定期导出数据到本地
6. 享受GPU加速带来的性能提升！

🎯 预期性能：
   - 添加速度：0.01-0.1秒/条（GPU）
   - 查询速度：0.01-0.05秒/次
   - 比本地CPU快100-1000倍

🔑 豆包API优势：
   - 无需OpenAI API Key
   - 中文支持更好
   - 成本更低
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
