# Mem0^g 回忆录项目 - 依赖安装指南

## 📋 目录

- [系统要求](#系统要求)
- [安装步骤](#安装步骤)
  - [1. 安装 Python](#1-安装-python)
  - [2. 创建虚拟环境](#2-创建虚拟环境)
  - [3. 安装 Python 依赖包](#3-安装-python-依赖包)
  - [4. 安装 Neo4j](#4-安装-neo4j)
  - [5. 配置环境变量](#5-配置环境变量)
- [快速测试](#快速测试)
- [常见问题](#常见问题)

---

## 系统要求

### 硬件要求
- **CPU**: 4 核心以上推荐
- **内存**: 8GB 以上（推荐 16GB）
- **硬盘**: 至少 10GB 可用空间
- **GPU**: 可选，用于加速嵌入模型计算

### 软件要求
- **操作系统**: Windows 10/11, macOS, 或 Linux
- **Python**: 3.9 或更高版本
- **Docker**: 用于运行 Neo4j 数据库（可选，也可以直接安装 Neo4j）

---

## 安装步骤

### 1. 安装 Python

#### Windows
1. 访问 [Python 官网](https://www.python.org/downloads/)
2. 下载 Python 3.9 或更高版本
3. 运行安装程序，**重要：勾选 "Add Python to PATH"**
4. 验证安装：
```bash
python --version
```

#### macOS
```bash
brew install python@3.9
```

#### Linux (Ubuntu/Debian)
```bash
sudo apt update
sudo apt install python3.9 python3.9-venv python3-pip
```

---

### 2. 创建虚拟环境

#### Windows
```bash
cd d:\projects\Capstone\Mem0
python -m venv mem0-env
mem0-env\Scripts\activate
```

#### macOS/Linux
```bash
cd /path/to/your/project
python3 -m venv mem0-env
source mem0-env/bin/activate
```

---

### 3. 安装 Python 依赖包

#### 核心依赖
```bash
pip install mem0ai==1.0.2
```

#### 向量存储和图数据库
```bash
pip install qdrant-client==1.16.2
pip install neo4j==6.1.0
pip install langchain-neo4j==0.8.0
```

#### 嵌入模型和 LLM
```bash
pip install sentence-transformers==5.2.2
pip install transformers==5.0.0
pip install torch==2.10.0
pip install openai==2.15.0
```

#### 其他依赖
```bash
pip install numpy==2.4.1
pip install rank-bm25
pip install python-dotenv
```

#### 一键安装所有依赖
```bash
pip install mem0ai==1.0.2 qdrant-client==1.16.2 neo4j==6.1.0 langchain-neo4j==0.8.0 sentence-transformers==5.2.2 transformers==5.0.0 torch==2.10.0 openai==2.15.0 numpy==2.4.1 rank-bm25 python-dotenv
```

---

### 4. 安装 Neo4j

#### 方式一：使用 Docker（推荐）

##### Windows
1. 下载并安装 [Docker Desktop](https://www.docker.com/products/docker-desktop/)
2. 启动 Docker Desktop
3. 运行 Neo4j 容器：
```bash
docker run -d \
  --name neo4j \
  -p 7474:7474 -p 7687:7687 \
  -e NEO4J_AUTH=neo4j/mem0password \
  neo4j:5.26.0-community
```

##### macOS/Linux
```bash
docker run -d \
  --name neo4j \
  -p 7474:7474 -p 7687:7687 \
  -e NEO4J_AUTH=neo4j/mem0password \
  neo4j:5.26.0-community
```

##### 验证 Neo4j 是否运行
```bash
docker ps
```
应该看到 neo4j 容器正在运行。

##### 访问 Neo4j 浏览器
打开浏览器访问：http://localhost:7474
- 用户名：`neo4j`
- 密码：`mem0password`

#### 方式二：直接安装 Neo4j

##### Windows
1. 访问 [Neo4j 下载页面](https://neo4j.com/download/)
2. 下载 Neo4j Community Edition
3. 解压并运行 `bin\neo4j.bat console`
4. 首次运行时设置密码为 `mem0password`

##### macOS
```bash
brew install neo4j
neo4j start
```

##### Linux (Ubuntu/Debian)
```bash
wget -O - https://debian.neo4j.com/neotechnology.gpg.key | sudo apt-key add -
echo 'deb https://debian.neo4j.com stable latest' | sudo tee /etc/apt/sources.list.d/neo4j.list
sudo apt update
sudo apt install neo4j
sudo systemctl start neo4j
```

---

### 5. 配置环境变量

创建 `.env` 文件（如果还没有）：

```bash
# Doubao API 配置（如果使用 Doubao API）
ARK_API_KEY=your_doubao_api_key_here
OPENAI_BASE_URL=https://ark.cn-beijing.volces.com/api/v3

# Neo4j 配置
NEO4J_URI=bolt://localhost:7687
NEO4J_USER=neo4j
NEO4J_PASSWORD=mem0password
```

**重要**：将 `your_doubao_api_key_here` 替换为您的实际 API 密钥。

---

## 快速测试

### 1. 测试 Neo4j 连接
```bash
python check_neo4j_simple.py
```

### 2. 运行完整测试
```bash
python test_graph_detailed.py
```

### 3. 清理 Neo4j 数据（如果需要）
```bash
python clear_neo4j.py
```

---

## 常见问题

### Q1: Docker 安装后无法启动
**A**: 确保 Docker Desktop 正在运行，并且有足够的系统资源。

### Q2: Neo4j 连接失败
**A**: 检查以下几点：
- Neo4j 容器是否正在运行：`docker ps`
- 端口是否被占用：检查 7474 和 7687 端口
- 防火墙是否阻止了连接

### Q3: pip 安装速度慢
**A**: 使用国内镜像源：
```bash
pip install -i https://pypi.tuna.tsinghua.edu.cn/simple mem0ai
```

### Q4: GPU 加速不生效
**A**: 确保安装了 CUDA 版本的 PyTorch：
```bash
pip install torch==2.10.0+cu118 -f https://download.pytorch.org/whl/torch_stable.html
```

### Q5: 内存不足
**A**: 可以减少批处理大小或使用较小的嵌入模型。

### Q6: Neo4j Community Edition 功能限制
**A**: 本项目已通过 Python 计算向量相似度，绕过了 Community Edition 的限制。

---

## 项目结构

```
Mem0/
├── mem0-env/              # Python 虚拟环境
├── test_graph_detailed.py # 完整测试脚本
├── check_neo4j_simple.py  # Neo4j 连接测试
├── clear_neo4j.py         # 清理 Neo4j 数据
├── .env                   # 环境变量配置
└── qdrant_test_db/        # Qdrant 本地存储（自动创建）
```

---

## 技术栈

| 组件 | 版本 | 用途 |
|------|------|------|
| Python | 3.9+ | 编程语言 |
| mem0ai | 1.0.2 | 记忆管理核心库 |
| qdrant-client | 1.16.2 | 向量数据库客户端 |
| neo4j | 6.1.0 | 图数据库客户端 |
| langchain-neo4j | 0.8.0 | LangChain Neo4j 集成 |
| sentence-transformers | 5.2.2 | 文本嵌入模型 |
| transformers | 5.0.0 | HuggingFace 变换器 |
| torch | 2.10.0 | 深度学习框架 |
| openai | 2.15.0 | OpenAI API 客户端（兼容 Doubao） |
| numpy | 2.4.1 | 数值计算库 |

---

## 下一步

安装完成后，您可以：

1. 运行 `test_graph_detailed.py` 测试完整功能
2. 修改配置以适应您的需求
3. 开始构建您的回忆录应用

---

## 获取帮助

如果遇到问题，请检查：
1. Python 版本是否符合要求
2. 所有依赖是否正确安装
3. Neo4j 是否正常运行
4. 环境变量是否正确配置

祝您使用愉快！🎉
