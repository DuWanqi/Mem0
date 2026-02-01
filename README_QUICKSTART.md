# Mem0^g 回忆录项目 - 快速开始

## 🎯 项目简介

这是一个基于 Mem0^g 的智能回忆录系统，能够：
- ✅ 自动提取记忆中的实体（人物、地点、事件）
- ✅ 构建知识图谱，建立实体间的关系
- ✅ 支持语义搜索，理解自然语言查询
- ✅ 使用本地嵌入模型，保护隐私

---

## 📦 快速安装

### Windows 用户

**方式一：自动安装（推荐）**
```bash
# 双击运行
install_windows.bat
```

**方式二：手动安装**
```bash
# 1. 创建虚拟环境
python -m venv mem0-env
mem0-env\Scripts\activate

# 2. 安装依赖
pip install -r requirements.txt

# 3. 启动 Neo4j（需要 Docker）
docker run -d --name neo4j -p 7474:7474 -p 7687:7687 -e NEO4J_AUTH=neo4j/mem0password neo4j:5.26.0-community
```

### macOS/Linux 用户

**方式一：自动安装（推荐）**
```bash
# 添加执行权限
chmod +x install_unix.sh

# 运行安装脚本
./install_unix.sh
```

**方式二：手动安装**
```bash
# 1. 创建虚拟环境
python3 -m venv mem0-env
source mem0-env/bin/activate

# 2. 安装依赖
pip install -r requirements.txt

# 3. 启动 Neo4j（需要 Docker）
docker run -d --name neo4j -p 7474:7474 -p 7687:7687 -e NEO4J_AUTH=neo4j/mem0password neo4j:5.26.0-community
```

---

## 🔑 配置 API 密钥

1. 打开 `.env` 文件
2. 替换您的 Doubao API 密钥：
```env
ARK_API_KEY=your_doubao_api_key_here
OPENAI_BASE_URL=https://ark.cn-beijing.volces.com/api/v3
```

**注意**：如果没有 Doubao API 密钥，可以申请免费试用或使用其他兼容 OpenAI 格式的 API。

---

## 🚀 运行测试

### 1. 测试 Neo4j 连接
```bash
python check_neo4j_simple.py
```

### 2. 运行完整测试
```bash
python test_graph_detailed.py
```

### 3. 访问 Neo4j 浏览器
打开浏览器访问：http://localhost:7474
- 用户名：`neo4j`
- 密码：`mem0password`

---

## 📚 使用示例

```python
from mem0 import Memory

config = {
    "vector_store": {
        "provider": "qdrant",
        "config": {
            "path": "./qdrant_test_db",
            "embedding_model_dims": 384
        }
    },
    "graph_store": {
        "provider": "neo4j",
        "config": {
            "url": "bolt://localhost:7687",
            "username": "neo4j",
            "password": "mem0password",
            "base_label": True
        },
        "threshold": 0.7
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
            "model": "doubao-1-5-pro-32k-250115",
            "temperature": 0.0
        }
    }
}

memory = Memory.from_config(config)

# 添加回忆
result = memory.add("去年夏天，我和家人一起去北京旅游，参观了故宫和长城")

# 搜索回忆
results = memory.search("我去过哪些地方？")

# 搜索图关系
graph_results = memory.graph.search("北京", user_id="default")
```

---

## 🛠️ 技术栈

| 组件 | 版本 | 用途 |
|------|------|------|
| mem0ai | 1.0.2 | 记忆管理核心库 |
| qdrant-client | 1.16.2 | 向量数据库 |
| neo4j | 6.1.0 | 图数据库 |
| sentence-transformers | 5.2.2 | 文本嵌入模型 |
| torch | 2.10.0 | 深度学习框架 |
| openai | 2.15.0 | API 客户端 |

---

## ❓ 常见问题

### Q: Neo4j 连接失败？
**A**: 检查 Docker 是否运行：`docker ps`

### Q: pip 安装速度慢？
**A**: 使用国内镜像：
```bash
pip install -i https://pypi.tuna.tsinghua.edu.cn/simple -r requirements.txt
```

### Q: 没有 GPU 怎么办？
**A**: 可以使用 CPU，速度会稍慢一些，但功能完全正常。

### Q: 如何清理数据？
**A**: 运行 `python clear_neo4j.py` 清理 Neo4j 数据。

---

## 📖 详细文档

- [完整安装指南](INSTALLATION_GUIDE.md)
- [Mem0^g 图功能指南](.trae/skills/mem0-graph-guide/SKILL.md)

---

## 🎓 学习资源

- [Mem0 官方文档](https://docs.mem0.ai/)
- [Neo4j 教程](https://neo4j.com/docs/)
- [Sentence Transformers 文档](https://www.sbert.net/)

---

## 💡 提示

1. 首次运行会下载嵌入模型，需要一些时间
2. 建议使用 GPU 加速以获得更好的性能
3. 可以通过修改配置文件调整参数

---

## 📞 获取帮助

如果遇到问题：
1. 检查 [完整安装指南](INSTALLATION_GUIDE.md)
2. 查看常见问题部分
3. 检查 Neo4j 是否正常运行

祝您使用愉快！🎉
