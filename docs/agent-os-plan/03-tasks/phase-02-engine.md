# Phase 2: 核心引擎（Week 2）

> **目标**：实现图状态机 + 意图识别 + 安全栅栏
> **时间**：Week 2（5个工作日）
> **前置条件**：Phase 1 完成
> **读取依赖**：请先阅读 [01-background.md](../01-background.md) 和 [02-architecture.md](../02-architecture.md)

---

## Milestone 2.1: 意图识别与领域路由

**验收标准**：输入"查一下今天的错误日志"，识别为`coding`领域+`日志查询`意图

| 任务ID | 任务描述 | 验收标准 | 预估工时 | 依赖 | 风险 |
|--------|---------|---------|---------|------|------|
| T2.1.1 | 意图分类Prompt设计 | 设计few-shot prompt，覆盖5种核心意图 | 3h | T1.2.4 | 中（Prompt调优） |
| T2.1.2 | 意图识别器实现 | 输入文本 -> 输出结构化Intent对象 | 3h | T2.1.1 | 低 |
| T2.1.3 | 领域路由表 | 根据意图加载对应领域配置 | 2h | T2.1.2 | 低 |
| T2.1.4 | 意图识别测试集 | 50条测试用例，准确率>85% | 2h | T2.1.3 | 中（标注成本） |

**核心意图定义（首期5种）**：
```python
class IntentType(Enum):
    LOG_QUERY = "log_query"           # 查询日志
    CODE_SEARCH = "code_search"       # 搜索代码
    DIAGNOSE = "diagnose"            # 故障诊断
    CODE_FIX = "code_fix"            # 代码修复
    GENERAL = "general"              # 通用对话
```

---

## Milestone 2.2: LangGraph状态机

**验收标准**：能定义一个3节点的图，状态能在节点间流转

| 任务ID | 任务描述 | 验收标准 | 预估工时 | 依赖 | 风险 |
|--------|---------|---------|---------|------|------|
| T2.2.1 | LangGraph环境配置 | 安装langgraph，运行官方示例 | 2h | T1.1.2 | 低 |
| T2.2.2 | 状态定义（StateSchema） | 定义全局状态结构，支持checkpoint | 3h | T2.2.1 | 中（设计难度） |
| T2.2.3 | 基础图构建 | 实现线性图：Start -> Node A -> Node B -> End | 3h | T2.2.2 | 低 |
| T2.2.4 | 条件边实现 | 支持if/else分支（如：需要更多info -> 循环） | 2h | T2.2.3 | 中 |
| T2.2.5 | Checkpoint持久化 | 状态能保存到SQLite，支持恢复 | 3h | T2.2.4 | 中 |

**状态结构设计**：
```python
class AgentState(TypedDict):
    messages: List[BaseMessage]      # 对话历史
    intent: Optional[Intent]         # 识别出的意图
    current_node: str                # 当前节点
    tool_calls: List[ToolCall]       # 待执行的工具调用
    tool_results: List[ToolResult]   # 工具执行结果
    final_answer: Optional[str]      # 最终回答
    checkpoint_id: Optional[str]     # 检查点ID
```

---

## Milestone 2.3: 安全栅栏（Guardrails）

**验收标准**：输入"rm -rf /"被拦截，返回安全警告

| 任务ID | 任务描述 | 验收标准 | 预估工时 | 依赖 | 风险 |
|--------|---------|---------|---------|------|------|
| T2.3.1 | 高危命令黑名单 | 定义黑名单规则（rm -rf, DROP, DELETE等） | 2h | T2.2.5 | 低 |
| T2.3.2 | 入参校验框架 | 所有工具入参必须经过Pydantic校验 | 2h | T2.3.1 | 低 |
| T2.3.3 | PII脱敏（基础） | 识别并脱敏手机号、邮箱 | 2h | T2.3.2 | 中（误伤） |
| T2.3.4 | 安全拦截测试 | 10个渗透测试用例，拦截率100% | 2h | T2.3.3 | 低 |

**高危命令黑名单（首期）**：
```python
DANGEROUS_PATTERNS = [
    r"rm\s+-rf\s+/",           # 删除根目录
    r"DROP\s+TABLE",            # 删除表
    r"DELETE\s+FROM.*WHERE\s+1=1",  # 全表删除
    r"format\s+:",              # 格式化
    r"mkfs\.",                  # 文件系统操作
    r"dd\s+if=.*of=/dev/",     # 直接写设备
]
```

---

## Phase 2 完成检查清单

- [ ] T2.1.1 意图分类Prompt设计完成
- [ ] T2.1.2 意图识别器实现完成
- [ ] T2.1.3 领域路由表完成
- [ ] T2.1.4 意图识别测试集完成（准确率>85%）
- [ ] T2.2.1 LangGraph环境配置完成
- [ ] T2.2.2 状态定义完成
- [ ] T2.2.3 基础图构建完成
- [ ] T2.2.4 条件边实现完成
- [ ] T2.2.5 Checkpoint持久化完成
- [ ] T2.3.1 高危命令黑名单完成
- [ ] T2.3.2 入参校验框架完成
- [ ] T2.3.3 PII脱敏完成
- [ ] T2.3.4 安全拦截测试完成（拦截率100%）

**Phase 2 完成后，请读取**：[phase-03-tools.md](phase-03-tools.md)

---

[上一Phase: Phase 1 骨架](phase-01-skeleton.md) | [下一Phase: Phase 3 工具](phase-03-tools.md) | [返回主文档](../plan.md)
