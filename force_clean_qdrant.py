import os
import shutil
import sys
import time

print("🔧 强制清理Qdrant向量数据")
print("=" * 60)

# 查找并删除所有Qdrant相关数据
qdrant_locations = [
    "./.qdrant",
    "./qdrant_data",
    "./qdrant_storage",
    "./qdrant",
    "./mem0_test_data",
    "./mem0_clean_test",
    "./mem0_json_test",
    "./mem0_chroma_test",
    "./mem0g_memory_data",
    "./chroma_db",
    "./storage",
    "./vector_db",
    "./data"
]

# 检查用户主目录
user_home = os.path.expanduser("~")
qdrant_locations.extend([
    os.path.join(user_home, ".qdrant"),
    os.path.join(user_home, "AppData", "Local", "Qdrant"),
    os.path.join(user_home, "AppData", "Roaming", "Qdrant"),
])

print("\n🧹 正在清理Qdrant数据...")
deleted_count = 0

for location in qdrant_locations:
    if os.path.exists(location):
        try:
            if os.path.isdir(location):
                # 递归删除目录
                shutil.rmtree(location)
                print(f"✅ 已删除目录：{location}")
                deleted_count += 1
            else:
                # 删除文件
                os.remove(location)
                print(f"✅ 已删除文件：{location}")
                deleted_count += 1
        except Exception as e:
            print(f"⚠️ 无法删除 {location}：{e}")

# 检查当前目录下所有可能的隐藏文件和目录
print("\n🔍 检查当前目录的隐藏文件...")
try:
    all_items = os.listdir(".")
    for item in all_items:
        if item.startswith('.') and ('qdrant' in item.lower() or 'mem0' in item.lower()):
            item_path = os.path.join(".", item)
            try:
                if os.path.isdir(item_path):
                    shutil.rmtree(item_path)
                    print(f"✅ 已删除隐藏目录：{item}")
                    deleted_count += 1
                else:
                    os.remove(item_path)
                    print(f"✅ 已删除隐藏文件：{item}")
                    deleted_count += 1
            except Exception as e:
                print(f"⚠️ 无法删除 {item}：{e}")
except Exception as e:
    print(f"⚠️ 检查隐藏文件失败：{e}")

print(f"\n📊 清理统计：共删除 {deleted_count} 个项目")

# 检查是否还有残留的Qdrant数据
print("\n🔍 检查残留数据...")
remaining_items = []
for location in qdrant_locations:
    if os.path.exists(location):
        remaining_items.append(location)

if remaining_items:
    print("⚠️ 发现残留数据：")
    for item in remaining_items:
        print(f"   - {item}")
    print("\n💡 建议手动删除这些目录")
else:
    print("✅ 所有Qdrant数据已清理完毕")

print("\n" + "=" * 60)
print("✅ 清理完成！现在可以重新测试Mem0")
print("=" * 60)

# 提示用户下一步操作
print("\n📋 下一步操作：")
print("1. 运行：python test_simple.py")
print("2. 如果还有问题，重启终端后再试")