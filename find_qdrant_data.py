import os
import shutil
import sys

print("🔍 深度查找Qdrant数据存储位置")
print("=" * 60)

# 检查Qdrant默认存储位置
qdrant_default_paths = [
    os.path.expanduser("~/.qdrant"),
    os.path.expanduser("~/AppData/Local/Qdrant"),
    os.path.expanduser("~/AppData/Roaming/Qdrant"),
    os.path.join(os.getenv("LOCALAPPDATA", ""), "Qdrant"),
    os.path.join(os.getenv("APPDATA", ""), "Qdrant"),
    "./.qdrant",
    "./qdrant_data",
    "./qdrant",
]

print("\n📂 检查Qdrant存储位置...")
found_qdrant = []

for path in qdrant_default_paths:
    if os.path.exists(path):
        found_qdrant.append(path)
        print(f"✅ 找到Qdrant数据：{path}")
        
        # 检查目录大小
        if os.path.isdir(path):
            total_size = 0
            for dirpath, dirnames, filenames in os.walk(path):
                for filename in filenames:
                    filepath = os.path.join(dirpath, filename)
                    try:
                        total_size += os.path.getsize(filepath)
                    except:
                        pass
            print(f"   大小：{total_size/1024:.2f} KB")
            
            # 列出子目录
            try:
                subdirs = [d for d in os.listdir(path) if os.path.isdir(os.path.join(path, d))]
                if subdirs:
                    print(f"   子目录：{', '.join(subdirs)}")
            except:
                pass

if not found_qdrant:
    print("❌ 未找到Qdrant数据存储位置")
else:
    print(f"\n📊 共找到 {len(found_qdrant)} 个Qdrant存储位置")

# 检查当前Python进程中的Qdrant客户端
print("\n🔧 检查Qdrant客户端...")
try:
    from qdrant_client import QdrantClient
    print("✅ Qdrant客户端已安装")
    
    # 尝试创建一个临时客户端来查看默认路径
    try:
        temp_client = QdrantClient(path="./temp_qdrant_check")
        print("✅ 可以创建Qdrant客户端")
        del temp_client
    except Exception as e:
        print(f"⚠️ 创建Qdrant客户端时出错：{e}")
except Exception as e:
    print(f"❌ Qdrant客户端检查失败：{e}")

# 提供清理建议
print("\n" + "=" * 60)
print("🛠️ 清理建议")
print("=" * 60)

if found_qdrant:
    print("\n找到以下Qdrant存储位置：")
    for i, path in enumerate(found_qdrant, 1):
        print(f"{i}. {path}")
    
    print("\n💡 建议操作：")
    print("1. 关闭所有Python进程")
    print("2. 手动删除上述Qdrant目录")
    print("3. 重启终端")
    print("4. 重新运行测试")
else:
    print("\n⚠️ 未找到Qdrant数据，但仍然出现维度错误")
    print("💡 可能的原因：")
    print("1. Qdrant数据存储在其他位置")
    print("2. 内存中有缓存的Qdrant客户端")
    print("3. 需要重启Python进程")

print("\n📋 强制清理命令（需要手动执行）：")
print("```powershell")
print("# 关闭所有Python进程")
print("Get-Process python | Stop-Process -Force")
print("")
print("# 删除Qdrant数据")
for path in found_qdrant:
    print(f"Remove-Item -Path '{path}' -Recurse -Force")
print("```")

print("\n" + "=" * 60)
print("🏁 检查完成")
print("=" * 60)