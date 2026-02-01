# Mem0^g 回忆录系统 - 规范使用指南

## 📚 目录

- [快速开始](#快速开始)
- [核心概念](#核心概念)
- [基本操作](#基本操作)
- [高级操作](#高级操作)
- [最佳实践](#最佳实践)
- [常见问题](#常见问题)
- [API 参考](#api-参考)

---

## 快速开始

### 1. 运行演示脚本

```bash
# 激活虚拟环境
mem0-env\Scripts\activate  # Windows
# 或
source mem0-env/bin/activate  # macOS/Linux

# 运行演示脚本
python memory_usage_guide.py
```

### 2. 在代码中使用

```python
from memory_usage_guide import MemoryManager

# 初始化记忆管理器
manager = MemoryManager()

# 添加记忆
result = manager.add_memory(
    content="2024年夏天，我和家人一起去北京旅游",
    metadata={"date": "2024-07-15", "location": "北京"}
)

# 搜索记忆
results = manager.search_memories("我去过哪些地方？")
```

---

## 核心概念

### 什么是记忆？

记忆是对个人经历、事件、想法等的记录。在 Mem0^g 中，每条记忆包含：

- **内容**：记忆的文本描述
- **元数据**：附加信息（日期、地点、标签等）
- **嵌入向量**：用于语义搜索的数值表示
- **实体**：从记忆中提取的关键信息（人物、地点等）
- **关系**：实体之间的连接

### 记忆的类型

虽然 Mem0^g 支持多种记忆类型（语义、情景、程序），但目前主要通过元数据来区分：

```python
# 通过元数据标记记忆类型
manager.add_memory(
    content="我学会了使用 Python",
    metadata={"type": "学习", "category": "技能"}
)
```

### 图结构

Mem0^g 会自动从记忆中提取实体和关系，构建知识图谱：

```
张三 --[前往]--> 北京
张三 --[参观]--> 故宫
北京 --[包含]--> 故宫
```

---

## 基本操作

### 1. 添加记忆

#### 单条添加

```python
from memory_usage_guide import MemoryManager

manager = MemoryManager()

# 基本添加
result = manager.add_memory(
    content="2024年夏天，我和家人一起去北京旅游，参观了故宫和长城"
)

# 带元数据的添加
result = manager.add_memory(
    content="2024年1月，我参加了公司的年度总结大会",
    metadata={
        "date": "2024-01-20",
        "location": "公司",
        "tags": ["工作", "会议"],
        "importance": 9,
        "type": "职业"
    }
)
```

#### 批量添加（推荐）

```python
memories = [
    {
        "content": "2024年1月，我参加了公司的年度总结大会",
        "metadata": {"date": "2024-01-20", "type": "工作"}
    },
    {
        "content": "2024年2月，我学会了使用 Python 进行数据分析",
        "metadata": {"date": "2024-02-15", "type": "学习"}
    },
    {
        "content": "2024年3月，我和朋友一起去上海看演唱会",
        "metadata": {"date": "2024-03-10", "type": "娱乐"}
    }
]

results = manager.add_memories_batch(memories)
```

### 2. 搜索记忆

#### 语义搜索

```python
# 搜索相关记忆
results = manager.search_memories("我去过哪些地方旅游？")

# 限制返回数量
results = manager.search_memories("我获得了什么奖项？", limit=3)

# 查看结果
for result in results:
    print(f"记忆: {result['memory']}")
    print(f"相似度: {result['score']:.4f}")
    print(f"元数据: {result.get('metadata', {})}")
    print("-" * 50)
```

#### 图关系搜索

```python
# 搜索与特定实体相关的关系
relations = manager.search_graph_relations("北京")

# 查看结果
for rel in relations:
    print(f"{rel['source']} --[{rel['relationship']}]--> {rel['destination']}")
    if 'similarity' in rel:
        print(f"相似度: {rel['similarity']:.4f}")
```

### 3. 获取记忆

#### 获取所有记忆

```python
all_memories = manager.get_all_memories()
print(f"总共有 {len(all_memories)} 条记忆")
```

#### 根据 ID 获取记忆

```python
memory = manager.get_memory_by_id("abc123")
if memory:
    print(f"记忆内容: {memory['memory']}")
```

---

## 高级操作

### 1. 更新记忆

```python
# 首先获取记忆 ID
result = manager.add_memory("2024年6月，我去了杭州旅游")
memory_id = result.get('id')

# 更新记忆内容
manager.update_memory(
    memory_id=memory_id,
    new_content="2024年6月，我去了杭州旅游，游览了西湖和灵隐寺"
)
```

### 2. 删除记忆

```python
# 首先获取记忆 ID
result = manager.add_memory("这是一条临时记忆")
memory_id = result.get('id')

# 删除记忆
manager.delete_memory(memory_id=memory_id)
```

### 3. 使用自定义配置

```python
custom_config = {
    "vector_store": {
        "provider": "qdrant",
        "config": {
            "path": "./my_qdrant_db",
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
        "threshold": 0.8  # 提高相似度阈值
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

manager = MemoryManager(config=custom_config)
```

### 4. 多用户管理

```python
# 为不同用户添加记忆
manager.add_memory("用户 A 的记忆", user_id="user_a")
manager.add_memory("用户 B 的记忆", user_id="user_b")

# 搜索特定用户的记忆
results = manager.search_memories("搜索内容", user_id="user_a")
```

---

## 最佳实践

### 1. 记忆内容编写规范

#### ✅ 好的例子

```python
# 清晰、具体、包含关键信息
manager.add_memory(
    "2024年7月15日，我和家人一起去了北京，参观了故宫和长城，"
    "在故宫看到了很多历史文物，在长城上走了很远，非常累但很开心",
    metadata={
        "date": "2024-07-15",
        "location": "北京",
        "participants": ["家人"],
        "duration": "3天"
    }
)
```

#### ❌ 不好的例子

```python
# 过于模糊、缺乏关键信息
manager.add_memory("去年夏天去旅游了")

# 过于抽象、难以理解
manager.add_memory("体验了历史文化的魅力")
```

### 2. 元数据使用规范

#### 标准元数据字段

| 字段 | 类型 | 说明 | 示例 |
|------|------|------|------|
| date | string | 事件日期（YYYY-MM-DD） | "2024-07-15" |
| location | string | 地点 | "北京" |
| participants | list | 参与者 | ["家人", "朋友"] |
| tags | list | 标签 | ["旅游", "历史"] |
| importance | int | 重要性（1-10） | 8 |
| type | string | 记忆类型 | "工作", "学习", "娱乐" |
| duration | string | 持续时间 | "3天", "2小时" |
| mood | string | 心情 | "开心", "感动" |

#### 元数据示例

```python
metadata = {
    "date": "2024-07-15",
    "location": "北京",
    "participants": ["家人", "朋友"],
    "tags": ["旅游", "历史", "文化"],
    "importance": 8,
    "type": "娱乐",
    "duration": "3天",
    "mood": "开心"
}
```

### 3. 批量操作规范

```python
# 批量添加时，建议每批不超过 100 条
batch_size = 100

for i in range(0, len(all_memories), batch_size):
    batch = all_memories[i:i + batch_size]
    manager.add_memories_batch(batch)
    print(f"已添加 {i + len(batch)} / {len(all_memories)} 条记忆")
```

### 4. 搜索查询规范

#### ✅ 好的查询

```python
# 具体的问题
manager.search_memories("我在2024年去过哪些城市旅游？")

# 包含上下文的查询
manager.search_memories("我在工作中获得了什么成就？")

# 多关键词查询
manager.search_memories("北京 长城 旅游")
```

#### ❌ 不好的查询

```python
# 过于简单
manager.search_memories("旅游")

# 模糊不清
manager.search_memories("那个")

# 过于宽泛
manager.search_memories("我")
```

### 5. 错误处理规范

```python
# 始终使用 try-except 捕获异常
try:
    result = manager.add_memory(content="记忆内容")
    print("添加成功")
except ValueError as e:
    print(f"参数错误: {e}")
except ConnectionError as e:
    print(f"连接错误: {e}")
except Exception as e:
    print(f"未知错误: {e}")
    # 记录错误日志
    import logging
    logging.error(f"添加记忆失败: {e}", exc_info=True)
```

### 6. 性能优化建议

```python
# 1. 使用批量操作
manager.add_memories_batch(memories)  # 快于多次 add_memory()

# 2. 合理设置搜索限制
results = manager.search_memories(query, limit=10)  # 不要太大

# 3. 定期清理不需要的记忆
if len(manager.get_all_memories()) > 10000:
    # 删除旧记忆或低重要性记忆
    pass

# 4. 使用 GPU 加速（如果可用）
# 配置文件中会自动检测并使用 GPU
```

### 7. 数据管理建议

```python
# 1. 定期备份
import json
import os

def backup_memories(manager, backup_dir="./backups"):
    os.makedirs(backup_dir, exist_ok=True)
    memories = manager.get_all_memories()
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_file = os.path.join(backup_dir, f"memories_{timestamp}.json")
    
    with open(backup_file, 'w', encoding='utf-8') as f:
        json.dump(memories, f, ensure_ascii=False, indent=2)
    
    print(f"备份完成: {backup_file}")

# 2. 避免重复添加
def is_duplicate(manager, content, threshold=0.95):
    results = manager.search_memories(content, limit=1)
    if results and results[0]['score'] > threshold:
        return True
    return False

# 3. 使用有意义的用户 ID
manager.add_memory("记忆内容", user_id="zhangsan_2024")
```

---

## 常见问题

### Q1: 如何处理大量历史数据？

**A**: 使用批量操作，分批添加：

```python
def import_large_dataset(data_file, batch_size=100):
    with open(data_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    for i in range(0, len(data), batch_size):
        batch = data[i:i + batch_size]
        manager.add_memories_batch(batch)
        print(f"进度: {i + len(batch)} / {len(data)}")
```

### Q2: 如何提高搜索准确性？

**A**: 
1. 编写更清晰的记忆内容
2. 使用具体的搜索查询
3. 调整相似度阈值
4. 添加相关元数据

### Q3: 如何处理重复记忆？

**A**: 在添加前检查相似度：

```python
def add_without_duplicate(manager, content, threshold=0.95):
    results = manager.search_memories(content, limit=1)
    if not results or results[0]['score'] < threshold:
        return manager.add_memory(content)
    else:
        print("发现相似记忆，跳过添加")
        return None
```

### Q4: 如何导出记忆数据？

**A**:

```python
def export_memories(manager, output_file):
    memories = manager.get_all_memories()
    
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(memories, f, ensure_ascii=False, indent=2)
    
    print(f"导出完成: {output_file}")
```

### Q5: 如何实现记忆分类？

**A**: 使用元数据标签：

```python
# 添加时指定类型
manager.add_memory(
    "我学会了使用 Python",
    metadata={"type": "学习", "category": "技能"}
)

# 搜索特定类型
all_memories = manager.get_all_memories()
learning_memories = [
    m for m in all_memories 
    if m.get('metadata', {}).get('type') == '学习'
]
```

---

## API 参考

### MemoryManager 类

#### 初始化

```python
MemoryManager(config=None)
```

**参数**:
- `config` (dict, optional): Mem0 配置字典

#### 方法

##### add_memory()

```python
add_memory(content, metadata=None, user_id=None)
```

添加单条记忆。

**参数**:
- `content` (str): 记忆内容
- `metadata` (dict, optional): 元数据
- `user_id` (str, optional): 用户 ID

**返回**: dict - 包含记忆 ID 和其他信息的字典

##### add_memories_batch()

```python
add_memories_batch(memories, user_id=None)
```

批量添加记忆。

**参数**:
- `memories` (list): 记忆列表
- `user_id` (str, optional): 用户 ID

**返回**: list - 添加结果列表

##### search_memories()

```python
search_memories(query, limit=5, user_id=None, filters=None)
```

搜索记忆。

**参数**:
- `query` (str): 搜索查询
- `limit` (int): 返回结果的最大数量
- `user_id` (str, optional): 用户 ID
- `filters` (dict, optional): 过滤条件

**返回**: list - 匹配的记忆列表

##### search_graph_relations()

```python
search_graph_relations(query, user_id=None, limit=10)
```

搜索图关系。

**参数**:
- `query` (str): 搜索查询
- `user_id` (str, optional): 用户 ID
- `limit` (int): 返回结果的最大数量

**返回**: list - 匹配的关系列表

##### get_all_memories()

```python
get_all_memories(user_id=None)
```

获取所有记忆。

**参数**:
- `user_id` (str, optional): 用户 ID

**返回**: list - 所有记忆的列表

##### get_memory_by_id()

```python
get_memory_by_id(memory_id, user_id=None)
```

根据 ID 获取记忆。

**参数**:
- `memory_id` (str): 记忆 ID
- `user_id` (str, optional): 用户 ID

**返回**: dict or None - 记忆详情

##### update_memory()

```python
update_memory(memory_id, new_content, user_id=None)
```

更新记忆。

**参数**:
- `memory_id` (str): 记忆 ID
- `new_content` (str): 新的记忆内容
- `user_id` (str, optional): 用户 ID

**返回**: dict - 更新结果

##### delete_memory()

```python
delete_memory(memory_id, user_id=None)
```

删除记忆。

**参数**:
- `memory_id` (str): 记忆 ID
- `user_id` (str, optional): 用户 ID

**返回**: bool - 是否删除成功

---

## 示例项目

### 完整的回忆录应用示例

```python
from memory_usage_guide import MemoryManager
from datetime import datetime

class MemoirApp:
    def __init__(self):
        self.manager = MemoryManager()
    
    def add_event(self, description, date, location, tags=None):
        """添加一个事件到回忆录"""
        metadata = {
            "date": date,
            "location": location,
            "tags": tags or [],
            "type": "事件"
        }
        return self.manager.add_memory(description, metadata)
    
    def search_events(self, query):
        """搜索事件"""
        return self.manager.search_memories(query)
    
    def get_events_by_date(self, start_date, end_date):
        """获取指定日期范围内的事件"""
        all_memories = self.manager.get_all_memories()
        return [
            m for m in all_memories
            if start_date <= m.get('metadata', {}).get('date', '') <= end_date
        ]
    
    def get_events_by_location(self, location):
        """获取指定地点的事件"""
        all_memories = self.manager.get_all_memories()
        return [
            m for m in all_memories
            if m.get('metadata', {}).get('location', '') == location
        ]

# 使用示例
app = MemoirApp()

# 添加事件
app.add_event(
    description="2024年夏天，我和家人一起去北京旅游，参观了故宫和长城",
    date="2024-07-15",
    location="北京",
    tags=["旅游", "家庭", "历史"]
)

# 搜索事件
results = app.search_events("我去过哪些地方旅游？")

# 获取特定日期范围内的事件
events = app.get_events_by_date("2024-01-01", "2024-12-31")
```

---

## 总结

本指南提供了 Mem0^g 回忆录系统的完整使用方法，包括：

- ✅ 基本操作：添加、搜索、获取记忆
- ✅ 高级操作：更新、删除、批量处理
- ✅ 最佳实践：内容编写、元数据使用、错误处理
- ✅ 性能优化：批量操作、搜索限制、数据管理

遵循这些规范，您可以高效地使用 Mem0^g 管理您的回忆录系统！

祝使用愉快！🎉
