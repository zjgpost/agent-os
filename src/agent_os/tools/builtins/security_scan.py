"""安全扫描工具。

职责：
    对代码仓库进行简化版安全扫描：依赖漏洞检查与 secrets 泄露检查。

作者：Agent OS Team
日期：2026-07-05
"""

import re
from pathlib import Path

from pydantic import BaseModel, Field

from agent_os.tools.base import BaseTool, ToolResult


class SecurityScanParameters(BaseModel):
    """安全扫描参数。"""

    repo_path: str = Field(default=".", description="仓库根目录")
    scan_type: str = Field(default="all", description="扫描类型：all、dependency、secret")


class SecurityScanTool(BaseTool):
    """对仓库进行依赖与敏感信息扫描。"""

    name = "security_scan"
    description = "扫描代码仓库的依赖漏洞与敏感信息泄露风险。"
    parameters_schema = SecurityScanParameters

    async def execute(self, repo_path: str = ".", scan_type: str = "all") -> ToolResult:
        """执行安全扫描。"""
        root = Path(repo_path)
        if not root.exists():
            return ToolResult(success=False, error=f"仓库路径不存在：{repo_path}")

        findings: list[str] = []

        if scan_type in {"all", "dependency"}:
            findings.extend(self._scan_dependencies(root))

        if scan_type in {"all", "secret"}:
            findings.extend(self._scan_secrets(root))

        if not findings:
            return ToolResult(success=True, output="未检测到明显安全风险。")

        return ToolResult(success=True, output="\n".join(findings))

    def _scan_dependencies(self, root: Path) -> list[str]:
        """检查依赖文件中是否存在已知问题模式。"""
        findings: list[str] = []
        req_files = list(root.rglob("requirements*.txt")) + list(root.rglob("pyproject.toml"))

        for req_file in req_files:
            content = req_file.read_text(encoding="utf-8", errors="ignore")
            # 标记硬编码版本或没有哈希校验的依赖（简化规则）
            for line in content.splitlines():
                line = line.strip()
                if not line or line.startswith("#"):
                    continue
                if "==" in line and any(pkg in line.lower() for pkg in BAD_DEPENDENCIES):
                    findings.append(f"依赖风险 [{req_file.relative_to(root)}]: {line}")

        return findings

    def _scan_secrets(self, root: Path) -> list[str]:
        """扫描常见敏感信息泄露模式。"""
        findings: list[str] = []
        patterns = [
            (re.compile(r"(?i)(api[_-]?key|secret[_-]?key|password|token)\s*[:=]\s*['\"][^'\"]{8,}['\"]"), "硬编码凭据"),
            (re.compile(r"\b(?:AKIA|ASIA)[A-Z0-9]{16}\b"), "AWS Access Key"),
            (re.compile(r"gh[pousr]_[A-Za-z0-9_]{36,}"), "GitHub Token"),
        ]

        skip_dirs = {".git", "__pycache__", ".venv", "node_modules", ".pytest_cache"}
        for path in root.rglob("*"):
            if any(part in skip_dirs for part in path.parts):
                continue
            if not path.is_file():
                continue
            try:
                content = path.read_text(encoding="utf-8", errors="ignore")
            except Exception:  # noqa: BLE001
                continue

            for lineno, line in enumerate(content.splitlines(), start=1):
                for pattern, label in patterns:
                    if pattern.search(line):
                        findings.append(
                            f"敏感信息 [{path.relative_to(root)}:{lineno}]: {label}"
                        )

        return findings


# 简化版已知问题依赖示例
BAD_DEPENDENCIES: set[str] = {
    "django",
    "flask",
    "requests",
    "urllib3",
    "certifi",
    "pyyaml",
    "jinja2",
}
