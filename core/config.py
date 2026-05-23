from __future__ import annotations

# 配置加载模块：将 YAML 配置文件 + 环境变量合并为 RuntimeConfig 对象
# 优先级：环境变量 > YAML 文件 > 代码默认值
# 环境变量方便 CI 在不修改文件的前提下切换设备或覆盖参数

from dataclasses import dataclass, field
import os
from pathlib import Path
from typing import Any

import yaml

from core.constants import DEFAULT_WAIT_SECONDS
from core.path_helper import QA_ROOT, current_logs_dir, current_report_dir, current_screenshots_dir


# ── 内部工具函数 ────────────────────────────────────────────────────────────────

def _as_bool(value: Any, default: bool = False) -> bool:
    # 兼容 YAML bool、字符串 "true"/"yes"/"1" 等多种写法
    if value is None:
        return default
    if isinstance(value, bool):
        return value
    return str(value).strip().lower() in {"1", "true", "yes", "y", "on"}


def _resolve_qa_path(raw_path: str | None) -> str:
    # 相对路径以 QA_ROOT 为基准解析；绝对路径直接返回
    if not raw_path:
        return ""
    path = Path(raw_path)
    if path.is_absolute():
        return str(path)
    return str((QA_ROOT / raw_path).resolve())


def _resolve_runtime_dir(
    raw_path: str | Path | None,
    default: Path,
    *,
    legacy_default: str | None = None,
) -> Path:
    if raw_path in (None, ""):
        return default
    # 兼容旧版配置中的相对路径字符串（如 "reports/screenshots"）
    if legacy_default and str(raw_path).strip() == legacy_default:
        return default
    path = Path(raw_path)
    if path.is_absolute():
        return path
    return (QA_ROOT / path).resolve()


def _normalize_capability_key(key: str) -> str:
    # 将 YAML 中的 snake_case 键（如 wda_local_port）转为 camelCase（wdaLocalPort）
    if "_" not in key:
        return key
    head, *tail = key.split("_")
    return head + "".join(part[:1].upper() + part[1:] for part in tail if part)


# ── 运行时配置数据结构 ──────────────────────────────────────────────────────────

@dataclass(slots=True)
class RuntimeConfig:
    appium_server: str
    platform_name: str
    automation_name: str
    device_name: str
    platform_version: str = ""
    udid: str = ""
    app_path: str = ""        # 为空时直接用 bundle_id 启动已安装的 App
    bundle_id: str = ""
    no_reset: bool = True
    full_reset: bool = False
    new_command_timeout: int = 240
    auto_accept_alerts: bool = False
    explicit_wait_seconds: int = DEFAULT_WAIT_SECONDS
    report_dir: Path = field(default_factory=current_report_dir)
    screenshot_dir: Path = field(default_factory=current_screenshots_dir)
    log_dir: Path = field(default_factory=current_logs_dir)
    extra_caps: dict[str, Any] = field(default_factory=dict)  # YAML 中未显式解析的额外 capability
    raw: dict[str, Any] = field(default_factory=dict)         # 原始 YAML 内容，供调试使用


# ── 配置加载主函数 ──────────────────────────────────────────────────────────────

def load_config(config_file: str | None = None) -> RuntimeConfig:
    # 配置文件路径优先级：函数参数 > QA_DEVICE_CONFIG 环境变量 > 默认示例文件
    config_path = Path(
        config_file or os.environ.get("QA_DEVICE_CONFIG", QA_ROOT / "config" / "ios_simulator.example.yml")
    ).resolve()
    with config_path.open("r", encoding="utf-8") as handle:
        raw = yaml.safe_load(handle) or {}

    device = raw.get("device", {})
    runtime = raw.get("runtime", {})
    report_dir = current_report_dir()

    # 各参数均支持环境变量覆盖，便于 CI 矩阵测试
    appium_server = os.environ.get("APPIUM_SERVER", raw.get("appium_server", "http://127.0.0.1:4723"))
    platform_name = os.environ.get("PLATFORM_NAME", device.get("platform_name", "iOS"))
    automation_name = os.environ.get("AUTOMATION_NAME", device.get("automation_name", "XCUITest"))
    device_name = os.environ.get("IOS_DEVICE_NAME", device.get("device_name", "iPhone 15"))
    platform_version = os.environ.get("IOS_PLATFORM_VERSION", device.get("platform_version", ""))
    udid = os.environ.get("IOS_UDID", device.get("udid", ""))
    app_path = _resolve_qa_path(os.environ.get("IOS_APP_PATH", device.get("app_path", "")))
    bundle_id = os.environ.get("IOS_BUNDLE_ID", device.get("bundle_id", ""))

    # 将 YAML device 节中未被上方显式解析的字段收集为 extra_caps，键名转为 camelCase
    extra_caps = {
        _normalize_capability_key(key): value
        for key, value in device.items()
        if key
        not in {
            "platform_name",
            "automation_name",
            "device_name",
            "platform_version",
            "udid",
            "app_path",
            "bundle_id",
            "no_reset",
            "full_reset",
            "new_command_timeout",
            "auto_accept_alerts",
        }
    }

    return RuntimeConfig(
        appium_server=appium_server,
        platform_name=platform_name,
        automation_name=automation_name,
        device_name=device_name,
        platform_version=platform_version,
        udid=udid,
        app_path=app_path,
        bundle_id=bundle_id,
        no_reset=_as_bool(os.environ.get("NO_RESET", device.get("no_reset")), True),
        full_reset=_as_bool(os.environ.get("FULL_RESET", device.get("full_reset")), False),
        new_command_timeout=int(os.environ.get("NEW_COMMAND_TIMEOUT", device.get("new_command_timeout", 240))),
        auto_accept_alerts=_as_bool(
            os.environ.get("AUTO_ACCEPT_ALERTS", device.get("auto_accept_alerts")),
            False,
        ),
        explicit_wait_seconds=int(runtime.get("explicit_wait_seconds", DEFAULT_WAIT_SECONDS)),
        report_dir=report_dir,
        screenshot_dir=_resolve_runtime_dir(
            os.environ.get("QA_SCREENSHOT_DIR") or runtime.get("screenshot_dir"),
            report_dir / "screenshots",
            legacy_default="reports/screenshots",
        ),
        log_dir=_resolve_runtime_dir(
            os.environ.get("QA_LOG_DIR") or runtime.get("log_dir"),
            report_dir / "logs",
            legacy_default="reports/logs",
        ),
        extra_caps=extra_caps,
        raw=raw,
    )
