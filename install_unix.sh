#!/bin/bash
# Mem0^g 回忆录项目 - macOS/Linux 快速安装脚本

echo "========================================"
echo "Mem0^g 回忆录项目 - 快速安装脚本"
echo "========================================"
echo ""

# 检查 Python 是否安装
if ! command -v python3 &> /dev/null; then
    echo "[错误] 未检测到 Python3，请先安装 Python 3.9 或更高版本"
    echo "macOS: brew install python@3.9"
    echo "Ubuntu/Debian: sudo apt install python3.9 python3.9-venv"
    exit 1
fi

echo "[1/5] 检查 Python 版本..."
python3 --version
echo ""

# 创建虚拟环境
echo "[2/5] 创建虚拟环境..."
if [ -d "mem0-env" ]; then
    echo "虚拟环境已存在，跳过创建"
else
    python3 -m venv mem0-env
    echo "虚拟环境创建成功"
fi
echo ""

# 激活虚拟环境
echo "[3/5] 激活虚拟环境..."
source mem0-env/bin/activate
echo ""

# 安装依赖
echo "[4/5] 安装 Python 依赖包..."
echo "这可能需要几分钟，请耐心等待..."
echo ""

pip install -r requirements.txt

if [ $? -ne 0 ]; then
    echo "[错误] 依赖安装失败"
    exit 1
fi

echo ""
echo "[5/5] 检查 Docker 是否安装..."
if ! command -v docker &> /dev/null; then
    echo "[警告] 未检测到 Docker"
    echo "请访问 https://www.docker.com/products/docker-desktop/ 下载安装"
    echo "或选择手动安装 Neo4j"
else
    echo "Docker 已安装"
    echo ""
    echo "启动 Neo4j 容器..."
    docker run -d --name neo4j -p 7474:7474 -p 7687:7687 -e NEO4J_AUTH=neo4j/mem0password neo4j:5.26.0-community
    
    if [ $? -ne 0 ]; then
        echo "[警告] Neo4j 容器启动失败"
        echo "可能容器已存在，请运行: docker ps -a"
    else
        echo "Neo4j 容器启动成功"
    fi
fi

echo ""
echo "========================================"
echo "安装完成！"
echo "========================================"
echo ""
echo "下一步："
echo "1. 配置 .env 文件中的 API 密钥"
echo "2. 运行测试: python test_graph_detailed.py"
echo "3. 访问 Neo4j 浏览器: http://localhost:7474"
echo "   用户名: neo4j"
echo "   密码: mem0password"
echo ""
