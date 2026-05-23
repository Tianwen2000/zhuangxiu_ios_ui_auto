from __future__ import annotations

# 截图工具模块：封装截图捕获、文件保存和 Allure 附件上传
# capture_screenshot 是主入口，save_screenshot 是仅需文件路径时的简化版本

import base64
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
import re

from core.path_helper import current_screenshots_dir, ensure_runtime_dirs

try:
    import allure
except ImportError:  # pragma: no cover
    allure = None


# ── 文件名安全处理 ──────────────────────────────────────────────────────────────

def _safe_name(value: str) -> str:
    # 将测试节点路径中的特殊字符替换为下划线，生成安全的文件名
    cleaned = re.sub(r"[^A-Za-z0-9._-]+", "_", value).strip("_")
    return cleaned or "screenshot"


# ── 截图产物数据结构 ────────────────────────────────────────────────────────────

@dataclass(frozen=True, slots=True)
class ScreenshotArtifact:
    path: Path
    label: str

    @property
    def base64(self) -> str:
        # 将截图文件编码为 base64，供 pytest-html extras 内嵌图片使用
        return base64.b64encode(self.path.read_bytes()).decode("ascii")

    def relative_to(self, root: Path) -> str:
        try:
            return str(self.path.relative_to(root))
        except ValueError:
            return str(self.path)


# ── 底层截图捕获（兼容不同 driver 实现）───────────────────────────────────────

def _screenshot_png(driver, fallback_path: Path) -> bytes:
    # 优先使用 get_screenshot_as_png（内存操作）；不支持时降级到 get_screenshot_as_file
    get_png = getattr(driver, "get_screenshot_as_png", None)
    if callable(get_png):
        data = get_png()
        if isinstance(data, str):
            return base64.b64decode(data)
        if data:
            return bytes(data)

    get_file = getattr(driver, "get_screenshot_as_file", None)
    if not callable(get_file):
        raise RuntimeError("Driver does not support screenshot capture")
    if not get_file(str(fallback_path)):
        raise RuntimeError("Driver returned false while saving screenshot")
    return fallback_path.read_bytes()


# ── Allure 附件上传 ─────────────────────────────────────────────────────────────

def attach_screenshot_to_allure(artifact: ScreenshotArtifact) -> None:
    if not allure:
        return
    allure.attach.file(
        str(artifact.path),
        name=artifact.label,
        attachment_type=allure.attachment_type.PNG,
    )


# ── 公共截图接口 ────────────────────────────────────────────────────────────────

def capture_screenshot(
    driver,
    name: str,
    target_dir: Path | None = None,
    *,
    label: str | None = None,
    attach_allure: bool = True,
) -> ScreenshotArtifact:
    # name 通常传入 pytest 节点 ID，会被 _safe_name 处理为安全文件名
    _, screenshots_dir, _, _ = ensure_runtime_dirs()
    directory = target_dir or screenshots_dir
    directory.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    file_path = directory / f"{timestamp}_{_safe_name(name)}.png"
    file_path.write_bytes(_screenshot_png(driver, file_path))
    artifact = ScreenshotArtifact(path=file_path, label=label or file_path.name)
    if attach_allure:
        attach_screenshot_to_allure(artifact)
    return artifact


def save_screenshot(driver, name: str, target_dir: Path | None = None) -> Path:
    # 简化版：只返回截图文件路径，适合 conftest 失败截图等场景
    file_path = capture_screenshot(driver, name, target_dir=target_dir).path
    return file_path
