"""
Mem0^g 回忆录系统 - 规范使用指南
=====================================

本脚本提供了 Mem0^g 的标准使用方法，包括：
- 记忆的添加（单个和批量）
- 记忆的搜索和检索
- 图关系的查询
- 记忆的管理（更新、删除）
- 最佳实践和注意事项

作者：Mem0^g 项目组
版本：1.0.0
日期：2026-02-01
"""

import os
from datetime import datetime
from typing import List, Dict, Any, Optional
from dotenv import load_dotenv
from mem0 import Memory

load_dotenv()


class MemoryManager:
    """
    记忆管理器 - 封装 Mem0^g 的核心功能
    
    提供规范的接口来管理个人回忆录系统中的记忆数据。
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        初始化记忆管理器
        
        Args:
            config: Mem0 配置字典，如果为 None 则使用默认配置
        
        Raises:
            ValueError: 当配置无效时
            ConnectionError: 当无法连接到 Neo4j 或 Qdrant 时
        """
        self.config = config or self._get_default_config()
        self.memory = Memory.from_config(self.config)
        self.user_id = "default"
        
        print("✅ 记忆管理器初始化成功")
        print(f"   - 嵌入模型: {self.config['embedder']['config']['model']}")
        print(f"   - 向量存储: {self.config['vector_store']['provider']}")
        print(f"   - 图存储: {self.config['graph_store']['provider']}")
        print(f"   - LLM: {self.config['llm']['config']['model']}")
    
    @staticmethod
    def _get_default_config() -> Dict[str, Any]:
        """
        获取默认配置
        
        Returns:
            默认配置字典
        """
        return {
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
                    "temperature": 0.0,
                    "api_key": os.getenv("ARK_API_KEY"),
                    "openai_base_url": os.getenv("OPENAI_BASE_URL", "https://ark.cn-beijing.volces.com/api/v3")
                }
            }
        }
    
    def add_memory(
        self,
        content: str,
        metadata: Optional[Dict[str, Any]] = None,
        user_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        添加单条记忆
        
        Args:
            content: 记忆内容，应该清晰、具体地描述事件或经历
            metadata: 可选的元数据，可以包含：
                - date: 事件日期 (YYYY-MM-DD)
                - location: 地点
                - tags: 标签列表
                - importance: 重要性评分 (1-10)
            user_id: 用户 ID，默认为 "default"
        
        Returns:
            包含记忆 ID 和其他信息的字典
        
        Example:
            >>> manager = MemoryManager()
            >>> result = manager.add_memory(
            ...     content="2024年夏天，我和家人一起去北京旅游，参观了故宫和长城",
            ...     metadata={
            ...         "date": "2024-07-15",
            ...         "location": "北京",
            ...         "tags": ["旅游", "家庭"],
            ...         "importance": 8
            ...     }
            ... )
        """
        if not content or not content.strip():
            raise ValueError("记忆内容不能为空")
        
        user_id = user_id or self.user_id
        
        print(f"\n📝 添加记忆: {content[:50]}...")
        
        try:
            result = self.memory.add(
                content,
                user_id=user_id,
                metadata=metadata
            )
            
            print(f"✅ 记忆添加成功")
            print(f"   - 记忆 ID: {result.get('id', 'N/A')}")
            print(f"   - 提取的实体: {len(result.get('entities', []))} 个")
            print(f"   - 提取的关系: {len(result.get('relations', []))} 个")
            
            return result
            
        except Exception as e:
            print(f"❌ 添加记忆失败: {str(e)}")
            raise
    
    def add_memories_batch(
        self,
        memories: List[Dict[str, Any]],
        user_id: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        批量添加记忆（推荐用于大量数据）
        
        Args:
            memories: 记忆列表，每个元素是一个字典，包含：
                - content: 记忆内容（必需）
                - metadata: 可选的元数据
            user_id: 用户 ID，默认为 "default"
        
        Returns:
            添加结果列表
        
        Example:
            >>> memories = [
            ...     {
            ...         "content": "2024年1月，我参加了公司的年度总结大会",
            ...         "metadata": {"date": "2024-01-20", "type": "工作"}
            ...     },
            ...     {
            ...         "content": "2024年2月，我学会了使用 Python 进行数据分析",
            ...         "metadata": {"date": "2024-02-15", "type": "学习"}
            ...     }
            ... ]
            >>> results = manager.add_memories_batch(memories)
        """
        if not memories:
            raise ValueError("记忆列表不能为空")
        
        user_id = user_id or self.user_id
        
        print(f"\n📦 批量添加 {len(memories)} 条记忆...")
        
        results = []
        for i, memory_data in enumerate(memories, 1):
            content = memory_data.get("content")
            metadata = memory_data.get("metadata")
            
            if not content:
                print(f"   ⚠️  跳过第 {i} 条：内容为空")
                continue
            
            try:
                result = self.memory.add(
                    content,
                    user_id=user_id,
                    metadata=metadata
                )
                results.append(result)
                print(f"   ✅ [{i}/{len(memories)}] 添加成功")
            except Exception as e:
                print(f"   ❌ [{i}/{len(memories)}] 添加失败: {str(e)}")
        
        print(f"\n✅ 批量添加完成")
        print(f"   - 成功: {len(results)} / {len(memories)} 条")
        
        return results
    
    def search_memories(
        self,
        query: str,
        limit: int = 5,
        user_id: Optional[str] = None,
        filters: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """
        搜索记忆（基于语义相似度）
        
        Args:
            query: 搜索查询，可以是自然语言描述
            limit: 返回结果的最大数量，默认为 5
            user_id: 用户 ID，默认为 "default"
            filters: 可选的过滤条件，例如：
                - metadata: 按元数据过滤
        
        Returns:
            匹配的记忆列表，按相似度排序
        
        Example:
            >>> results = manager.search_memories("我去过哪些地方旅游？")
            >>> for result in results:
            ...     print(f"{result['memory']}: {result['score']:.2f}")
        """
        if not query or not query.strip():
            raise ValueError("搜索查询不能为空")
        
        user_id = user_id or self.user_id
        
        print(f"\n🔍 搜索记忆: {query}")
        
        try:
            result = self.memory.search(
                query=query,
                limit=limit,
                user_id=user_id,
                filters=filters
            )
            
            results = result.get("results", [])
            
            print(f"✅ 找到 {len(results)} 条相关记忆")
            
            for i, item in enumerate(results, 1):
                if isinstance(item, dict):
                    memory = item.get('memory', item.get('content', 'N/A'))
                    score = item.get('score', 0)
                    print(f"\n   [{i}] 相似度: {score:.4f}")
                    print(f"       记忆: {str(memory)[:80]}...")
                    if 'metadata' in item:
                        print(f"       元数据: {item['metadata']}")
                else:
                    print(f"\n   [{i}] {str(item)[:80]}...")
            
            return results
            
        except Exception as e:
            print(f"❌ 搜索失败: {str(e)}")
            raise
    
    def search_graph_relations(
        self,
        query: str,
        user_id: Optional[str] = None,
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        """
        搜索图关系（基于实体和关系）
        
        Args:
            query: 搜索查询，通常是实体名称或相关描述
            user_id: 用户 ID，默认为 "default"
            limit: 返回结果的最大数量，默认为 10
        
        Returns:
            匹配的关系列表
        
        Example:
            >>> relations = manager.search_graph_relations("北京")
            >>> for rel in relations:
            ...     print(f"{rel['source']} --[{rel['relationship']}]--> {rel['destination']}")
        """
        if not query or not query.strip():
            raise ValueError("搜索查询不能为空")
        
        user_id = user_id or self.user_id
        
        print(f"\n🕸️  搜索图关系: {query}")
        
        try:
            filters = {"user_id": user_id}
            results = self.memory.graph.search(
                query=query,
                filters=filters,
                limit=limit
            )
            
            print(f"✅ 找到 {len(results)} 个关系")
            
            for i, rel in enumerate(results, 1):
                if isinstance(rel, dict):
                    source = rel.get('source', 'N/A')
                    relationship = rel.get('relationship', 'N/A')
                    destination = rel.get('destination', 'N/A')
                    print(f"\n   [{i}] {source} --[{relationship}]--> {destination}")
                    if 'similarity' in rel:
                        print(f"       相似度: {rel['similarity']:.4f}")
                else:
                    print(f"\n   [{i}] {str(rel)[:80]}...")
            
            return results
            
        except Exception as e:
            print(f"❌ 图关系搜索失败: {str(e)}")
            raise
    
    def get_all_memories(
        self,
        user_id: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        获取所有记忆
        
        Args:
            user_id: 用户 ID，默认为 "default"
        
        Returns:
            所有记忆的列表
        """
        user_id = user_id or self.user_id
        
        print(f"\n📚 获取所有记忆...")
        
        try:
            results = self.memory.get_all(user_id=user_id)
            
            print(f"✅ 共有 {len(results)} 条记忆")
            
            return results
            
        except Exception as e:
            print(f"❌ 获取记忆失败: {str(e)}")
            raise
    
    def get_memory_by_id(
        self,
        memory_id: str,
        user_id: Optional[str] = None
    ) -> Optional[Dict[str, Any]]:
        """
        根据 ID 获取特定记忆
        
        Args:
            memory_id: 记忆 ID
            user_id: 用户 ID，默认为 "default"
        
        Returns:
            记忆详情，如果不存在则返回 None
        """
        user_id = user_id or self.user_id
        
        print(f"\n📖 获取记忆 ID: {memory_id}")
        
        try:
            results = self.memory.get(memory_id, user_id=user_id)
            
            if results:
                print(f"✅ 找到记忆")
                return results[0]
            else:
                print(f"❌ 未找到记忆")
                return None
                
        except Exception as e:
            print(f"❌ 获取记忆失败: {str(e)}")
            raise
    
    def update_memory(
        self,
        memory_id: str,
        new_content: str,
        user_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        更新记忆内容
        
        Args:
            memory_id: 记忆 ID
            new_content: 新的记忆内容
            user_id: 用户 ID，默认为 "default"
        
        Returns:
            更新结果
        
        Example:
            >>> result = manager.update_memory(
            ...     memory_id="abc123",
            ...     new_content="2024年夏天，我和家人一起去北京旅游，参观了故宫、长城和天安门"
            ... )
        """
        if not memory_id:
            raise ValueError("记忆 ID 不能为空")
        if not new_content or not new_content.strip():
            raise ValueError("新内容不能为空")
        
        user_id = user_id or self.user_id
        
        print(f"\n✏️  更新记忆 ID: {memory_id}")
        
        try:
            result = self.memory.update(
                memory_id=memory_id,
                data=new_content
            )
            
            print(f"✅ 记忆更新成功")
            
            return result
            
        except Exception as e:
            print(f"❌ 更新记忆失败: {str(e)}")
            raise
    
    def delete_memory(
        self,
        memory_id: str,
        user_id: Optional[str] = None
    ) -> bool:
        """
        删除记忆
        
        Args:
            memory_id: 记忆 ID
            user_id: 用户 ID，默认为 "default"
        
        Returns:
            是否删除成功
        """
        if not memory_id:
            raise ValueError("记忆 ID 不能为空")
        
        user_id = user_id or self.user_id
        
        print(f"\n🗑️  删除记忆 ID: {memory_id}")
        
        try:
            self.memory.delete(memory_id)
            
            print(f"✅ 记忆删除成功")
            
            return True
            
        except Exception as e:
            print(f"❌ 删除记忆失败: {str(e)}")
            raise


def demonstrate_basic_usage():
    """
    演示基本使用方法
    """
    print("=" * 80)
    print("Mem0^g 基本使用演示")
    print("=" * 80)
    
    # 初始化记忆管理器
    manager = MemoryManager()
    
    # 示例 1: 添加单条记忆
    print("\n" + "=" * 80)
    print("示例 1: 添加单条记忆")
    print("=" * 80)
    
    result = manager.add_memory(
        content="2024年夏天，我和家人一起去北京旅游，参观了故宫和长城",
        metadata={
            "date": "2024-07-15",
            "location": "北京",
            "tags": ["旅游", "家庭", "历史"],
            "importance": 8
        }
    )
    
    # 示例 2: 批量添加记忆
    print("\n" + "=" * 80)
    print("示例 2: 批量添加记忆")
    print("=" * 80)
    
    memories = [
        {
            "content": "2024年1月，我参加了公司的年度总结大会，获得了优秀员工奖",
            "metadata": {"date": "2024-01-20", "type": "工作", "importance": 9}
        },
        {
            "content": "2024年2月，我学会了使用 Python 进行数据分析，完成了第一个项目",
            "metadata": {"date": "2024-02-15", "type": "学习", "importance": 7}
        },
        {
            "content": "2024年3月，我和朋友一起去上海看演唱会，见到了最喜欢的歌手",
            "metadata": {"date": "2024-03-10", "type": "娱乐", "importance": 8}
        },
        {
            "content": "2024年4月，我开始学习摄影，拍摄了很多城市风景照片",
            "metadata": {"date": "2024-04-05", "type": "爱好", "importance": 6}
        },
        {
            "content": "2024年5月，我参加了半程马拉松比赛，成功完赛",
            "metadata": {"date": "2024-05-20", "type": "运动", "importance": 9}
        }
    ]
    
    manager.add_memories_batch(memories)
    
    # 示例 3: 搜索记忆
    print("\n" + "=" * 80)
    print("示例 3: 搜索记忆")
    print("=" * 80)
    
    manager.search_memories("我去过哪些地方旅游？")
    manager.search_memories("我获得了什么奖项？")
    manager.search_memories("我学会了什么新技能？")
    
    # 示例 4: 搜索图关系
    print("\n" + "=" * 80)
    print("示例 4: 搜索图关系")
    print("=" * 80)
    
    manager.search_graph_relations("北京")
    manager.search_graph_relations("公司")
    manager.search_graph_relations("上海")
    
    # 示例 5: 获取所有记忆
    print("\n" + "=" * 80)
    print("示例 5: 获取所有记忆")
    print("=" * 80)
    
    all_memories = manager.get_all_memories()
    print(f"\n总共有 {len(all_memories)} 条记忆")


def demonstrate_advanced_usage():
    """
    演示高级使用方法
    """
    print("\n" + "=" * 80)
    print("Mem0^g 高级使用演示")
    print("=" * 80)
    
    manager = MemoryManager()
    
    # 示例 1: 更新记忆
    print("\n" + "=" * 80)
    print("示例 1: 更新记忆")
    print("=" * 80)
    
    # 首先添加一条记忆
    result = manager.add_memory(
        content="2024年6月，我去了杭州旅游",
        metadata={"date": "2024-06-01", "location": "杭州"}
    )
    
    memory_id = result.get('id')
    if memory_id:
        # 更新记忆
        manager.update_memory(
            memory_id=memory_id,
            new_content="2024年6月，我去了杭州旅游，游览了西湖和灵隐寺"
        )
    
    # 示例 2: 删除记忆
    print("\n" + "=" * 80)
    print("示例 2: 删除记忆")
    print("=" * 80)
    
    # 添加一条临时记忆
    result = manager.add_memory(
        content="这是一条临时记忆，稍后会被删除"
    )
    
    memory_id = result.get('id')
    if memory_id:
        # 删除记忆
        manager.delete_memory(memory_id=memory_id)


def demonstrate_best_practices():
    """
    演示最佳实践
    """
    print("\n" + "=" * 80)
    print("Mem0^g 最佳实践")
    print("=" * 80)
    
    print("""
1. 记忆内容编写规范
   - 使用清晰、具体的语言描述事件
   - 包含时间、地点、人物等关键信息
   - 避免过于模糊或抽象的描述
   
   好的例子：
   "2024年7月15日，我和家人一起去了北京，参观了故宫和长城"
   
   不好的例子：
   "去年夏天去旅游了"

2. 元数据使用规范
   - date: 使用 YYYY-MM-DD 格式
   - location: 具体的地点名称
   - tags: 使用有意义的标签列表
   - importance: 1-10 的整数评分
   
   示例：
   {
       "date": "2024-07-15",
       "location": "北京",
       "tags": ["旅游", "家庭", "历史"],
       "importance": 8
   }

3. 批量操作规范
   - 对于大量数据，使用批量添加方法
   - 每批建议不超过 100 条记忆
   - 批量操作前先验证数据格式

4. 搜索查询规范
   - 使用自然语言描述
   - 包含关键词和上下文
   - 避免过于简单的查询
   
   好的查询：
   "我在2024年去过哪些城市旅游？"
   
   不好的查询：
   "旅游"

5. 错误处理规范
   - 始终使用 try-except 捕获异常
   - 记录错误日志
   - 提供友好的错误提示
   
   示例：
   try:
       result = manager.add_memory(content="...")
   except ValueError as e:
       print(f"参数错误: {e}")
   except Exception as e:
       print(f"系统错误: {e}")

6. 性能优化建议
   - 批量操作优于单条操作
   - 合理设置搜索结果的 limit
   - 定期清理不需要的记忆
   - 使用 GPU 加速嵌入计算（如果可用）

7. 数据管理建议
   - 定期备份记忆数据
   - 为重要记忆添加元数据
   - 使用有意义的用户 ID
   - 避免重复添加相同内容
    """)


def main():
    """
    主函数 - 运行所有演示
    """
    print("\n" + "=" * 80)
    print("Mem0^g 回忆录系统 - 规范使用指南")
    print("=" * 80)
    print("\n本脚本演示了 Mem0^g 的标准使用方法")
    print("请按照以下步骤学习：")
    print("1. 基本使用演示")
    print("2. 高级使用演示")
    print("3. 最佳实践说明")
    print("\n" + "=" * 80)
    
    try:
        # 运行演示
        demonstrate_basic_usage()
        demonstrate_advanced_usage()
        demonstrate_best_practices()
        
        print("\n" + "=" * 80)
        print("演示完成！")
        print("=" * 80)
        print("\n您现在可以开始使用 Mem0^g 管理您的回忆录了！")
        print("如有问题，请参考最佳实践部分或联系技术支持。")
        print("\n祝使用愉快！🎉")
        
    except Exception as e:
        print(f"\n❌ 演示过程中发生错误: {str(e)}")
        print("请检查：")
        print("1. Neo4j 是否正常运行")
        print("2. 环境变量是否正确配置")
        print("3. 依赖是否正确安装")


if __name__ == "__main__":
    main()
