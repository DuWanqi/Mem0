# ========================================
# Kaggle依赖安装
# ========================================
print("📦 安装依赖包...")
print("=" * 60)

!pip install -q mem0ai
!pip install -q sentence-transformers
!pip install -q qdrant-client
!pip install -q torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
!pip install -q openai

print("✅ 依赖安装完成！\n")

# ========================================
# 性能诊断脚本
# ========================================
from mem0 import Memory
import time
import torch
import os
import shutil
from sentence_transformers import SentenceTransformer

print("🔍 Mem0性能诊断 - Kaggle GPU版")
print("=" * 60)

# 检测GPU
if torch.cuda.is_available():
    gpu_name = torch.cuda.get_device_name(0)
    print(f"✅ GPU：{gpu_name}")
    device = "cuda"
else:
    print("⚠️ 未检测到GPU")
    device = "cpu"

# 获取豆包API Key
try:
    from kaggle_secrets import UserSecretsClient
    user_secrets = UserSecretsClient()
    ark_api_key = user_secrets.get_secret("ARK_API_KEY")
except Exception as e:
    ark_api_key = os.environ.get("ARK_API_KEY")

if not ark_api_key:
    print("❌ 未找到ARK_API_KEY")
    exit(1)

os.environ["OPENAI_API_KEY"] = ark_api_key
os.environ["OPENAI_BASE_URL"] = "https://ark.cn-beijing.volces.com/api/v3"

# 清理之前的测试数据
print("\n🧹 清理之前的测试数据...")
for path in ["/kaggle/working/qdrant_direct_test", "/kaggle/working/qdrant_full", "/kaggle/working/memoir_data_full"]:
    if os.path.exists(path):
        try:
            shutil.rmtree(path)
            print(f"   ✅ 删除：{path}")
        except Exception as e:
            print(f"   ⚠️ 删除失败：{path} ({e})")

# 测试数据
test_texts = [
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

# 测试1：纯嵌入速度
print("\n" + "=" * 60)
print("🧪 测试1：纯嵌入速度（SentenceTransformer）")
print("=" * 60)

model = SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2')
model = model.to(device)

start_time = time.time()
embeddings = model.encode(test_texts, convert_to_numpy=True)
end_time = time.time()

pure_embed_time = end_time - start_time
print(f"✅ 嵌入 {len(test_texts)} 条文本")
print(f"   总耗时：{pure_embed_time:.3f}秒")
print(f"   平均：{pure_embed_time/len(test_texts):.3f}秒/条")

# 测试2：豆包API响应速度
print("\n" + "=" * 60)
print("🧪 测试2：豆包API响应速度")
print("=" * 60)

from openai import OpenAI

client = OpenAI(
    api_key=ark_api_key,
    base_url="https://ark.cn-beijing.volces.com/api/v3"
)

test_prompt = "请简单回复：你好"

llm_times = []
for i in range(3):
    start_time = time.time()
    response = client.chat.completions.create(
        model="doubao-1-5-pro-32k-250115",
        messages=[{"role": "user", "content": test_prompt}],
        max_tokens=10
    )
    end_time = time.time()
    llm_times.append(end_time - start_time)

avg_llm_time = sum(llm_times) / len(llm_times)
print(f"✅ 豆包API响应（{len(llm_times)}次测试）")
print(f"   平均：{avg_llm_time:.3f}秒")
print(f"   最快：{min(llm_times):.3f}秒")
print(f"   最慢：{max(llm_times):.3f}秒")

# 测试3：Mem0完整流程
print("\n" + "=" * 60)
print("🧪 测试3：Mem0完整流程（包含LLM）")
print("=" * 60)

config_mem0 = {
    "storage": {
        "type": "json",
        "path": "/kaggle/working/memoir_data_diag"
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
            "collection_name": "memoir_diag",
            "path": "/kaggle/working/qdrant_diag",
            "embedding_model_dims": 384
        }
    }
}

memory = Memory.from_config(config_mem0)

start_time = time.time()
for text in test_texts:
    memory.add(text, user_id="diagnostic_user")
end_time = time.time()

mem0_full_time = end_time - start_time
print(f"✅ Mem0添加 {len(test_texts)} 条记忆")
print(f"   总耗时：{mem0_full_time:.3f}秒")
print(f"   平均：{mem0_full_time/len(test_texts):.3f}秒/条")

# 测试4：Mem0查询速度
print("\n" + "=" * 60)
print("🧪 测试4：Mem0查询速度")
print("=" * 60)

queries = [
    "我什么时候学会骑自行车的？",
    "我在大学参加过什么比赛？",
    "我什么时候结婚的？"
]

total_search_time = 0
for query in queries:
    start_time = time.time()
    results = memory.search(query, user_id="diagnostic_user", limit=2)
    end_time = time.time()
    search_time = end_time - start_time
    total_search_time += search_time
    
    print(f"\n🤔 {query}")
    print(f"⏱️ {search_time:.3f}秒")

print(f"\n📊 查询平均：{total_search_time/len(queries):.3f}秒/次")

# 性能分析
print("\n" + "=" * 60)
print("📊 性能分析")
print("=" * 60)

print(f"""
1. 纯嵌入速度（GPU）：
   {pure_embed_time/len(test_texts):.3f}秒/条
   
2. 豆包API响应时间：
   {avg_llm_time:.3f}秒
   
3. Mem0完整流程：
   {mem0_full_time/len(test_texts):.3f}秒/条
   比纯嵌入慢：{mem0_full_time/pure_embed_time:.1f}倍
   
4. Mem0查询速度：
   {total_search_time/len(queries):.3f}秒/次
""")

# 瓶颈分析
print("🔍 瓶颈分析：")

# 计算各部分耗时
embedding_overhead = pure_embed_time
llm_overhead = mem0_full_time - embedding_overhead

print(f"""
理论分解：
   嵌入：{embedding_overhead:.3f}秒 ({embedding_overhead/mem0_full_time*100:.1f}%)
   LLM+其他：{llm_overhead:.3f}秒 ({llm_overhead/mem0_full_time*100:.1f}%)
""")

# 判断瓶颈
if llm_overhead > mem0_full_time * 0.8:
    print("🔴 主要瓶颈：LLM处理")
    print("   建议：")
    print("   1. 使用更快的LLM模型（如doubao-lite）")
    print("   2. 批量添加记忆：memory.add_batch()")
    print("   3. 考虑使用本地LLM（如Ollama）")
    print("   4. 减少LLM调用的复杂度")
elif embedding_overhead > mem0_full_time * 0.5:
    print("🟡 次要瓶颈：嵌入处理")
    print("   建议：")
    print("   1. 确认GPU正确使用（已检测到Tesla T4）")
    print("   2. 使用更小的嵌入模型")
else:
    print("🟢 性能良好")

# 优化建议
print("\n" + "=" * 60)
print("💡 优化建议")
print("=" * 60)

print("""
1. 如果LLM是瓶颈（最可能）：
   - 使用更快的模型（如doubao-lite）
   - 批量添加记忆（减少LLM调用次数）
   - 考虑使用本地LLM（如Ollama）
   - 减少LLM调用的复杂度

2. 如果嵌入是瓶颈：
   - 确认GPU正确使用（已检测到Tesla T4）
   - 使用更小的嵌入模型（如all-MiniLM-L6-v2已经是小模型）
   - 批量处理嵌入

3. 批量处理优化：
   - 使用memory.add_batch()而不是循环add()
   - 可以显著减少LLM调用次数
""")

# 创建批量处理示例
print("\n" + "=" * 60)
print("📝 批量处理示例代码")
print("=" * 60)

batch_example = '''
# 批量添加记忆（比循环add快很多）
memories_batch = [
    {"content": "记忆1", "metadata": {"key": "value"}},
    {"content": "记忆2", "metadata": {"key": "value"}},
    {"content": "记忆3", "metadata": {"key": "value"}},
]

# 使用add_batch（推荐）
memory.add_batch(memories_batch, user_id="user_id")
'''

print(batch_example)

print("\n" + "=" * 60)
print("🏁 诊断完成")
print("=" * 60)
