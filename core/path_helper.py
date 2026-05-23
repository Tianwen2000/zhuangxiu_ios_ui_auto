import os
from pathlib import Path

# 项目路径工具模块：统一管理报告、截图、日志目录的路径解析
# QA_REPORT_DIR 环境变量可在 CI 中指定自定义输出目录，本地默认写入 reports/

# 项目根目录（即 xiang mang mu1/）
QA_ROOT = Path(__file__).resolve().parents[1]

# 报告基础目录（本地默认值）
REPORTS_BASE_DIR = QA_ROOT / "reports"


# ── 路径解析工具 ────────────────────────────────────────────────────────────────

def _resolve_runtime_path(raw_path: str | Path | None, default: Path) -> Path:
    # 为空时返回默认路径；相对路径以 QA_ROOT 为基准解析
    if raw_path in (None, ""):
        return default
    path = Path(raw_path)
    if path.is_absolute():
        return path
    return (QA_ROOT / path).resolve()


# ── 运行时目录路径（每次调用读取当前环境变量）──────────────────────────────────

def current_report_dir() -> Path:
    # 优先读取 QA_REPORT_DIR 环境变量，CI 通过该变量按 run_id 隔离目录
    return _resolve_runtime_path(os.environ.get("QA_REPORT_DIR"), REPORTS_BASE_DIR)


def current_screenshots_dir() -> Path:
    return current_report_dir() / "screenshots"


def current_logs_dir() -> Path:
    return current_report_dir() / "logs"


def current_allure_results_dir() -> Path:
    return current_report_dir() / "allure-results"


def has_run_report_dir() -> bool:
    # 判断是否通过环境变量指定了自定义报告目录（用于区分 CI 和本地运行）
    return bool(os.environ.get("QA_REPORT_DIR"))


# ── 目录创建 ────────────────────────────────────────────────────────────────────

def ensure_reports_base_dir() -> Path:
    # 确保本地 reports/ 基础目录存在，防止首次运行报错
    REPORTS_BASE_DIR.mkdir(parents=True, exist_ok=True)
    return REPORTS_BASE_DIR


def ensure_runtime_dirs(base_dir: Path | None = None) -> tuple[Path, Path, Path, Path]:
    # 创建本次运行所需的全部目录：report / screenshots / logs / allure-results
    ensure_reports_base_dir()
    if base_dir is None and not has_run_report_dir():
        report_dir = REPORTS_BASE_DIR
        screenshots_dir = report_dir / "screenshots"
        logs_dir = report_dir / "logs"
        allure_results_dir = report_dir / "allure-results"
        screenshots_dir.mkdir(exist_ok=True)
        logs_dir.mkdir(exist_ok=True)
        return report_dir, screenshots_dir, logs_dir, allure_results_dir
    report_dir = base_dir or current_report_dir()
    screenshots_dir = report_dir / "screenshots"
    logs_dir = report_dir / "logs"
    allure_results_dir = report_dir / "allure-results"
    for path in (report_dir, screenshots_dir, logs_dir, allure_results_dir):
        path.mkdir(parents=True, exist_ok=True)
    return report_dir, screenshots_dir, logs_dir, allure_results_dir
