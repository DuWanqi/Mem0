---
name: "mem0-graph-guide"
description: "Comprehensive guide for Mem0^g graph functionality including configuration, requirements, and troubleshooting. Invoke when user asks about Mem0 graph features, Neo4j setup, or graph memory issues."
---

# Mem0^g 图功能完整指南

## 📋 概述

Mem0^g 是 Mem0 的图增强版本，通过引入图数据库（如 Neo4j）来建模和存储实体及其之间的复杂关系。

### 核心概念

- **Mem0^g (Mem0 Graph)**：Mem0 的图增强版本，支持图记忆
- **Graph Memory**：使用图数据库存储实体和关系
- **Vector Memory**：使用向量数据库存储语义相似性
- **混合检索**：结合向量检索和图检索

## 🏗️ 架构说明

### Mem0^g 的三层架构

```
┌─────────────────────────────────┐
│     Mem0^g (应用层)              │
│  - 实体提取                        │
│  - 关系提取                        │
│  - 图检索算法                      │
│  - 混合检索                        │
└──────────┬────────────────────────────┘
           │
    ┌──────┴────────┐
    │                 │
    ▼                 ▼
┌─────────┐   ┌─────────┐
│ Neo4j   │   │ Qdrant   │
│图数据库   │   │向量数据库  │
└─────────┘   └─────────┘
```

### 关键组件

| 组件 | 功能 | 说明 |
|-------|------|------|
| **MemoryGraph** | 图存储抽象层，管理图数据库连接 |
| **VectorStore** | 向量存储，支持 Qdrant、ChromaDB 等 |
| **Embedder** | 嵌入模型，将文本转换为向量 |
| **LLM** | 大语言模型，用于提取实体和关系 |
| **Reranker** | 重排序器，优化检索结果 |

## 🔧 配置要求

### 1. 基础配置

```python
from mem0 import Memory

config = {
    # 图功能配置（必需）
    "graph": {
        "enabled": True,  # 启用图功能
        "store": "default",  # 图存储类型
        "embedding_model": "sentence-transformers/all-MiniLM-L6-v2",
        "similarity_threshold": 0.7,
        "config": {  # 图数据库连接配置
            "url": "bolt://localhost:7687",
            "username": "neo4j",
            "password": "your_password"
        }
    },
    
    # 向量存储配置（必需）
    "vector_store": {
        "provider": "qdrant",  # 或 chromadb, faiss
        "config": {
            "path": "./qdrant_db",  # 本地路径
            "embedding_model_dims": 384  # 必须匹配嵌入模型维度
        }
    },
    
    # 嵌入模型配置（必需）
    "embedder": {
        "provider": "huggingface",  # 或 openai, cohere
        "config": {
            "model": "sentence-transformers/all-MiniLM-L6-v2"
        }
    },
    
    # LLM 配置（必需，用于实体提取）
    "llm": {
        "provider": "openai",  # 或 azure_openai, anthropic, cohere
        "config": {
            "model": "gpt-4o",  # 或其他模型
            "temperature": 0.7,
            "max_tokens": 1000
        }
    },
    
    # 存储配置（可选）
    "storage": {
        "type": "json",  # 或 sqlite
        "path": "./mem0_data"
    }
}

memory = Memory.from_config(config)
```

### 2. 支持的图存储

| 存储类型 | `store` 值 | 说明 | 需要的依赖 |
|---------|-------------|------|------------|
| **Neo4j** | `default` | `langchain-neo4j` |
| **Memgraph** | `memgraph` | `memgraph` |
| **Neptune** | `neptune` | AWS Neptune SDK |
| **NeptuneDB** | `neptunedb` | AWS Neptune SDK |
| **Kuzu** | `kuzu` | `kuzu` |

**注意**：
- `networkx` 在文档中提到，但**未实现**
- 使用不支持的 `store` 值会导致 `ValueError`

### 3. LLM 要求

#### 支持的 LLM 提供商

| 提供商 | `provider` 值 | 图功能支持 | 说明 |
|--------|--------------|------------|------|
| **OpenAI** | `openai` | ✅ 完全支持 | 推荐 |
| **Azure OpenAI** | `azure_openai` | ✅ 完全支持 | 需要 Azure 配置 |
| **Anthropic** | `anthropic` | ⚠️ 部分支持 | 可能需要额外配置 |
| **Cohere** | `cohere` | ⚠️ 部分支持 | 可能需要额外配置 |
| **其他** | `ollama`, `deepseek`, `qwen` | ❌ 不支持图功能 | 只支持向量检索 |

#### 豆包 API 配置

豆包 API 通过 OpenAI 兼容接口使用，配置如下：

```python
"llm": {
    "provider": "openai",  # 使用 OpenAI 兼容接口
    "config": {
        "model": "doubao-1-5-pro-32k-250115",
        "temperature": 0.7,
        "max_tokens": 1000
    }
}

# 设置环境变量
import os
os.environ["OPENAI_API_KEY"] = "your_doubao_api_key"
os.environ["OPENAI_BASE_URL"] = "https://ark.cn-beijing.volces.com/api/v3"
```

**重要**：豆包 API 必须支持**工具调用（Function Calling）**才能提取实体和关系。

### 4. 嵌入模型要求

| 模型 | 维度 | 说明 |
|------|------|------|
| **all-MiniLM-L6-v2** | 384 | 推荐，轻量级 |
| **all-mpnet-base-v2** | 768 | 更高精度 |
| **bge-large-zh-v1.5** | 1024 | 中文优化 |

**配置**：
```python
"embedder": {
    "provider": "huggingface",
    "config": {
        "model": "sentence-transformers/all-MiniLM-L6-v2"
    }
}
```

## 🚀 部署指南

### 方案 1：本地部署（推荐）

#### 步骤 1：安装依赖

```bash
# 创建虚拟环境
python -m venv mem0-env
source mem0-env/bin/activate  # Linux/Mac
# 或
mem0-env\Scripts\activate  # Windows

# 安装核心包
pip install mem0ai
pip install sentence-transformers
pip install qdrant-client

# 安装图存储依赖（根据选择的图数据库）
pip install langchain-neo4j  # Neo4j
# 或
pip install memgraph  # Memgraph
```

#### 步骤 2：启动 Neo4j（使用 Docker）

```bash
# 拉取镜像
docker pull neo4j:5.15-community

# 启动容器
docker run -d \
  --name neo4j \
  -p 7474:7474 \
  -p 7687:7687 \
  -e NEO4J_AUTH=neo4j/your_password \
  neo4j:5.15-community

# 验证运行
docker ps | findstr neo4j
docker logs neo4j --tail 20
```

**访问 Neo4j Browser**：
- URL: http://localhost:7474
- 用户名: `neo4j`
- 密码: `your_password`

#### 步骤 3：创建测试脚本

```python
from mem0 import Memory
import os

# 配置豆包 API
os.environ["OPENAI_API_KEY"] = "your_doubao_api_key"
os.environ["OPENAI_BASE_URL"] = "https://ark.cn-beijing.volces.com/api/v3"

config = {
    "graph": {
        "enabled": True,
        "store": "default",
        "embedding_model": "sentence-transformers/all-MiniLM-L6-v2",
        "similarity_threshold": 0.7,
        "config": {
            "url": "bolt://localhost:7687",
            "username": "neo4j",
            "password": "your_password"
        }
    },
    "storage": {
        "type": "json",
        "path": "./mem0_graph_data"
    },
    "embedder": {
        "provider": "huggingface",
        "config": {
            "model": "sentence-transformers/all-MiniLM-L6-v2"
        }
    },
    "vector_store": {
        "provider": "qdrant",
        "config": {
            "path": "./qdrant_db",
            "embedding_model_dims": 384
        }
    },
    "llm": {
        "provider": "openai",
        "config": {
            "model": "doubao-1-5-pro-32k-250115",
            "temperature": 0.7,
            "max_tokens": 1000
        }
    }
}

memory = Memory.from_config(config)

# 添加记忆
result = memory.add("张三是我的大学同学", user_id="test_user")
print(f"添加结果: {result}")

# 查询记忆
results = memory.search("张三的朋友是谁？", user_id="test_user")
print(f"查询结果: {results}")
```

### 方案 2：Kaggle 部署

```python
# 使用 Neo4j Aura 云服务
import os

config = {
    "graph": {
        "enabled": True,
        "store": "default",
        "embedding_model": "sentence-transformers/all-MiniLM-L6-v2",
        "similarity_threshold": 0.7
    },
}

# 检查是否配置了 Neo4j Aura
neo4j_aura_uri = os.environ.get("NEO4J_AURA_URI")
neo4j_aura_user = os.environ.get("NEO4J_AURA_USER")
neo4j_aura_password = os.environ.get("NEO4J_AURA_PASSWORD")

if neo4j_aura_uri and neo4j_aura_user and neo4j_aura_password:
    config["graph"]["config"] = {
        "url": neo4j_aura_uri,
        "username": neo4j_aura_user,
        "password": neo4j_aura_password
    }
else:
    # 禁用图功能
    config["graph"]["enabled"] = False
```

**Kaggle Secrets 配置**：
- `ARK_API_KEY`: 豆包 API 密钥
- `NEO4J_AURA_URI`: Neo4j Aura 连接地址
- `NEO4J_AURA_USER`: Neo4j Aura 用户名
- `NEO4J_AURA_PASSWORD`: Neo4j Aura 密码

## 🔍 故障排查

### 问题 1：图关系未返回

**症状**：
- `memory.search()` 返回的结果中没有 `relations` 字段
- Neo4j 中没有数据（`MATCH (n) RETURN count(n)` 返回 0）

**可能原因**：

#### 1. LLM 不支持工具调用

**检查方法**：
```python
# 查看调试日志
import logging
logging.basicConfig(level=logging.DEBUG)

# 添加记忆时查看 LLM 响应
result = memory.add("测试记忆", user_id="test_user")
print(f"LLM 响应: {result}")
```

**解决方案**：
- 使用支持工具调用的 LLM（OpenAI、Azure OpenAI）
- 检查 API 密钥是否正确
- 检查 API 端点是否可访问

#### 2. 实体提取失败

**检查方法**：
```python
# 直接调用图存储的 add 方法
from mem0 import Memory

memory = Memory.from_config(config)

# 添加记忆
graph_result = memory.graph.add("张三是我的大学同学", {"user_id": "test_user"})
print(f"图存储返回: {graph_result}")
```

**解决方案**：
- 检查 LLM 是否正确提取实体
- 尝试使用更明确的文本（包含实体和关系）
- 调整 `similarity_threshold` 参数

#### 3. Neo4j 连接失败

**检查方法**：
```bash
# 检查 Neo4j 是否运行
docker ps | findstr neo4j

# 查看 Neo4j 日志
docker logs neo4j --tail 30

# 测试连接
docker exec neo4j cypher-shell -u neo4j -p your_password "MATCH (n) RETURN count(n)"
```

**解决方案**：
- 确认 Neo4j 容器正在运行
- 检查连接配置（URL、用户名、密码）
- 检查端口是否被占用（7474, 7687）

### 问题 2：初始化失败

#### 错误：`ImportError: langchain-neo4j is not installed`

**解决方案**：
```bash
pip install langchain-neo4j
```

#### 错误：`ValueError: graph store 'networkx' is not supported`

**原因**：`networkx` 在文档中提到但未实现

**解决方案**：
```python
# 使用支持的图存储
"graph": {
    "store": "default",  # Neo4j
    # 或
    "store": "memgraph",  # Memgraph
}
```

#### 错误：`shapes (0,1536) and (768,) not aligned`

**原因**：嵌入模型维度不匹配

**解决方案**：
```python
"vector_store": {
    "config": {
        "embedding_model_dims": 384  # 必须匹配 all-MiniLM-L6-v2
    }
}
```

### 问题 3：性能问题

#### 优化建议

1. **使用本地嵌入模型**：
   - 避免每次调用 API
   - 使用 `huggingface` provider

2. **批量添加记忆**：
   ```python
   memories = ["记忆1", "记忆2", "记忆3"]
   result = memory.add_batch(memories, user_id="test_user")
   ```

3. **调整相似度阈值**：
   ```python
   "graph": {
       "similarity_threshold": 0.7  # 降低阈值以获得更多结果
   }
   ```

## 📊 API 参考

### Memory 类主要方法

| 方法 | 说明 | 返回值 |
|------|------|--------|
| `add()` | 添加记忆 | `{"results": [...], "relations": [...]}` |
| `search()` | 搜索记忆 | `{"results": [...], "relations": [...]}` |
| `get_all()` | 获取所有记忆 | `{"results": [...], "relations": [...]}` |
| `delete()` | 删除记忆 | `{"deleted": [...]}` |

### GraphStore 类主要方法

| 方法 | 说明 |
|------|------|
| `add()` | 添加实体和关系到图 |
| `search()` | 搜索图数据 |
| `get_all()` | 获取所有图数据 |
| `delete_all()` | 删除所有图数据 |

## 🎯 最佳实践

### 1. 配置建议

- **使用 OpenAI 或 Azure OpenAI**：图功能完全支持
- **使用本地嵌入模型**：提高性能，降低成本
- **使用 Neo4j**：功能最完善，社区支持好
- **设置合理的相似度阈值**：0.7-0.9 之间

### 2. 数据准备

- **包含明确的实体和关系**：如"张三是李四的朋友"
- **使用丰富的上下文**：提供足够的上下文信息
- **避免过于简短的文本**：可能导致提取失败

### 3. 监控和调试

- **启用调试日志**：
  ```python
  import logging
  logging.basicConfig(level=logging.DEBUG)
  ```

- **检查 Neo4j 数据**：
  ```bash
  docker exec neo4j cypher-shell -u neo4j -p password "MATCH (n) RETURN count(n)"
  ```

- **监控 API 调用**：检查 LLM 响应格式

## 📚 参考资源

- **官方文档**：https://docs.mem0.ai/
- **GitHub 仓库**：https://github.com/mem0ai/mem0
- **Neo4j 文档**：https://neo4j.com/docs/
- **Neo4j Aura**：https://neo4j.com/cloud/aura/
- **豆包 API**：https://www.volcengine.com/docs

## ⚠️ 常见误区

### 1. 认为 Mem0^g 必须使用 Neo4j

**错误**：Mem0^g 可以使用任何图存储

**正确**：Neo4j 是推荐的，但不是必需的。可以使用 Memgraph、Kuzu 等。

### 2. 认为图功能会自动分类记忆

**错误**：图功能会自动分类为语义/情景记忆

**正确**：图功能只提取实体和关系，不进行记忆类型分类。记忆类型需要显式指定。

### 3. 认为所有 LLM 都支持图功能

**错误**：任何 LLM 都可以用于图功能

**正确**：只有支持工具调用的 LLM 才能提取实体和关系。豆包 API 必须支持工具调用。

## 🔬 测试检查清单

使用此清单验证 Mem0^g 图功能是否正常工作：

- [ ] Neo4j 容器正在运行
- [ ] Neo4j 可以连接（`docker exec neo4j cypher-shell`）
- [ ] Mem0 初始化成功（无错误）
- [ ] 添加记忆成功（返回 memory ID）
- [ ] Neo4j 中有数据（`MATCH (n) RETURN count(n)` > 0）
- [ ] 查询返回图关系（`relations` 字段不为空）
- [ ] 图关系包含实体和关系信息

## 📝 示例代码

### 完整示例

```python
import os
from mem0 import Memory

# 配置豆包 API
os.environ["OPENAI_API_KEY"] = "your_doubao_api_key"
os.environ["OPENAI_BASE_URL"] = "https://ark.cn-beijing.volces.com/api/v3"

config = {
    "graph": {
        "enabled": True,
        "store": "default",
        "embedding_model": "sentence-transformers/all-MiniLM-L6-v2",
        "similarity_threshold": 0.7,
        "config": {
            "url": "bolt://localhost:7687",
            "username": "neo4j",
            "password": "your_password"
        }
    },
    "storage": {
        "type": "json",
        "path": "./mem0_graph_data"
    },
    "embedder": {
        "provider": "huggingface",
        "config": {
            "model": "sentence-transformers/all-MiniLM-L6-v2"
        }
    },
    "vector_store": {
        "provider": "qdrant",
        "config": {
            "path": "./qdrant_db",
            "embedding_model_dims": 384
        }
    },
    "llm": {
        "provider": "openai",
        "config": {
            "model": "doubao-1-5-pro-32k-250115",
            "temperature": 0.7,
            "max_tokens": 1000
        }
    }
}

memory = Memory.from_config(config)

# 添加记忆
memories = [
    "张三是我的大学同学，我们一起在北京大学学习计算机科学。",
    "李四是张三的朋友，他们在同一个公司工作。",
    "王五是我的邻居，他是一名医生。",
    "张三和李四经常一起去健身房锻炼。",
    "王五和张三也是朋友，他们经常一起打篮球。"
]

for mem in memories:
    result = memory.add(mem, user_id="test_user")
    print(f"添加: {result}")

# 查询记忆
query = "张三的朋友是谁？"
results = memory.search(query, user_id="test_user", limit=3)

print(f"\n查询: {query}")
if isinstance(results, dict):
    print(f"记忆数: {len(results.get('results', []))}")
    print(f"关系数: {len(results.get('relations', []))}")
    
    for i, result in enumerate(results.get('results', []), 1):
        print(f"\n结果 {i}:")
        print(f"  内容: {result.get('memory', 'N/A')}")
        print(f"  相似度: {result.get('score', 0):.4f}")
        
        relations = result.get('relations', [])
        if relations:
            print(f"  图关系: {len(relations)} 个")
            for j, rel in enumerate(relations, 1):
                print(f"    {j}. {rel}")
```
