from __future__ import annotations

# 用例加载模块：从 YAML 文件读取冒烟用例，转换为 SmokeCase 对象
# SmokeCase 是不可变数据结构，通过 automation_key 与 TestExecutor 的方法名映射

from dataclasses import dataclass
from pathlib import Path

import yaml

from core.path_helper import QA_ROOT


# 默认用例文件路径
DEFAULT_SUITE_PATH = QA_ROOT / "cases" / "furnish_smoke_cases_v1.0.1-1.yml"


# ── 用例数据结构 ────────────────────────────────────────────────────────────────
# frozen=True 保证用例对象不可修改；slots=True 减少内存占用
@dataclass(frozen=True, slots=True)
class SmokeCase:
    case_id: int
    title: str
    module: str
    version: str
    precondition: str
    steps: tuple[str, ...]
    expected: str
    automation_key: str   # 对应 TestExecutor 中同名方法，由 run() 通过 getattr 调用
    tags: tuple[str, ...]

    @property
    def pytest_id(self) -> str:
        # 生成 pytest 参数化 ID，格式：用例编号-自动化方法名（下划线换连字符）
        slug = self.automation_key.replace("_", "-")
        return f"{self.case_id}-{slug}"


# ── 用例加载函数 ────────────────────────────────────────────────────────────────
def load_smoke_cases(suite_path: str | Path | None = None) -> list[SmokeCase]:
    path = Path(suite_path or DEFAULT_SUITE_PATH)
    payload = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    cases = payload.get("cases", [])
    return [
        SmokeCase(
            case_id=int(item["id"]),
            title=item["title"],
            module=item["module"],
            version=str(item.get("version", "")),
            precondition=item.get("precondition", ""),
            steps=tuple(item.get("steps", [])),
            expected=item["expected"],
            automation_key=item["automation_key"],
            tags=tuple(item.get("tags", [])),
        )
        for item in cases
    ]
