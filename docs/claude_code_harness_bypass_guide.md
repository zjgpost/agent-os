# Claude Code 安全门绕过指南

## 问题诊断

这是 **Claude Code 客户端 harness 层的安全策略**，不是项目代码里的 GateGuard。

- `source` 命令被识别为"执行 shell 代码"的危险操作
- 即使已授权主代理，harness 对 `source`、`eval`、`exec`、重定向、管道等 Shell 特性仍会强制弹窗确认
- **项目级 hooks 可通过配置禁用，但 Claude Code 客户端的权限确认无法通过提示词或用户授权完全绕过**

---

## 问题根源

| 问题 | 说明 |
|------|------|
| 错误语法 | `source .venv/Scripts/activate` 是 **Linux/macOS 语法** |
| Windows 正确做法 | 应使用 `.venv\Scripts\activate.bat` 或 `activate.ps1` |
| 最佳实践 | **不需要显式激活虚拟环境**，直接调用解释器即可 |

---

## 解决方案

### 方案一：直接使用虚拟环境的 Python（推荐）

```bash
# 不用 source，直接调用虚拟环境的 Python 解释器
.venv\Scripts\python.exe -m pip install -e .
.venv\Scripts\python.exe -m pytest
.venv\Scripts\python.exe src\agent_os\main.py
```

更简洁写法：
```bash
.venv\Scripts\python -m pip install -e .
.venv\Scripts\python -m pytest
```

**优点**：最干净，不会触发任何安全门确认

---

### 方案二：使用 `call` 命令（如果必须 activate）

```bash
# CMD 语法
call .venv\Scripts\activate.bat

# 执行完后，当前窗口环境已激活
python -m pip install -e .
```

⚠️ 注意：`call` 也可能触发 harness 检查，不推荐

---

### 方案三：完全避免 activate，用路径调用

**最干净、不会触发任何安全门**的方式：

```bash
# 安装依赖
.venv\Scripts\pip.exe install -e .

# 运行测试
.venv\Scripts\pytest.exe

# 运行主程序
.venv\Scripts\python.exe -m agent_os.main

# 或开发模式
.venv\Scripts\python.exe -m uvicorn agent_os.api:app --reload
```

---

### 方案四：配置 Claude Code 使用虚拟环境解释器

在 Claude Code 的配置中指定 Python 路径，让它默认使用虚拟环境：

```bash
# 在 Claude Code 中设置默认解释器
which python
# 改为
.venv\Scripts\python.exe
```

或在项目根目录创建配置（如果 Claude Code 支持）

---

## 跨平台配置写法

如果写入配置文件（如 `Makefile`、`justfile`、CI 脚本），使用跨平台兼容写法：

### Makefile

```makefile
# 自动检测操作系统
ifeq ($(OS),Windows_NT)
    PYTHON := .venv/Scripts/python.exe
    SHELL := cmd
else
    PYTHON := .venv/bin/python
    SHELL := /bin/bash
endif

install:
	$(PYTHON) -m pip install -e .

test:
	$(PYTHON) -m pytest

dev:
	$(PYTHON) -m uvicorn agent_os.api:app --reload
```

### Justfile

```just
# 跨平台 justfile
set windows-shell := ["cmd", "/c"]

python := if os() == "windows" { ".venv\\Scripts\\python.exe" } else { ".venv/bin/python" }

install:
    {{python}} -m pip install -e .

test:
    {{python}} -m pytest

run:
    {{python}} -m agent_os.main
```

### package.json scripts（Node 风格）

```json
{
  "scripts": {
    "install:deps": ".venv/Scripts/python.exe -m pip install -e .",
    "test": ".venv/Scripts/python.exe -m pytest",
    "dev": ".venv/Scripts/python.exe -m uvicorn agent_os.api:app --reload"
  }
}
```

---

## 减少弹窗打扰的方法

当弹窗出现时：
1. 选择 **Yes**
2. 勾选 **"记住此选择"**（如果有该选项）
3. 后续同类 `source` 操作就不会再询问

---

## 总结：推荐替换表

| 原命令（触发安全门） | 替换为（不触发安全门） |
|---------------------|----------------------|
| `source .venv/Scripts/activate` | 直接省略，使用完整路径 |
| `source .venv/bin/activate` | `.venv/bin/python -m ...` |
| `python -m pytest` | `.venv/Scripts/python.exe -m pytest` |
| `pip install -e .` | `.venv/Scripts/pip.exe install -e .` |
| `uvicorn agent_os.api:app` | `.venv/Scripts/python.exe -m uvicorn agent_os.api:app` |

---

## 核心原则

> **Windows 上永远不要使用 `source` 命令激活虚拟环境。**
> 
> 直接通过完整路径调用 `.venv\Scripts\python.exe` 或 `.venv\Scripts\pip.exe`，既符合 Windows 规范，又能完全绕过 Claude Code harness 的安全弹窗。
