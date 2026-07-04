# ADR-003: 使用Pgvector作为向量数据库

## 状态
已接受 | 2026-07-04

## 背景
需要向量数据库存储代码嵌入，用于语义检索。

## 选项
1. **Pgvector**：PostgreSQL扩展，轻量
2. **Pinecone**：托管向量数据库，性能优秀
3. **Zilliz/Milvus**：开源向量数据库，功能丰富
4. **Qdrant**：开源，高性能

## 决策
选择**选项1：Pgvector**

## 理由
- 与PostgreSQL一体，无需额外服务
- 本地开发友好，Docker一键启动
- 代码库规模通常<10万文件，Pgvector性能足够
- 减少外部依赖，降低部署复杂度

## 后果
- **正面**：简单、轻量、与现有数据层统一
- **负面**：大规模数据（>100万）性能下降
- **缓解**：数据量增长后可迁移到专用向量库

## 相关
- [01-background.md](../01-background.md)
- [03-tasks/phase-04-plugin.md](../03-tasks/phase-04-plugin.md)

---

[返回主文档](../plan.md)
