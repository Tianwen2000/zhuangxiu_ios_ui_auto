from __future__ import annotations

# 上传操作弹窗组件：点击上传区域后弹出，提供「相册」「拍照」「取消」三个选项
# 每个操作均有 accessibility_id 定位器作为主选，文案定位器作为兜底

from selenium.common.exceptions import TimeoutException, WebDriverException

from core.base_page import BasePage
from core.locator import L, Locator


class UploadActionSheet(BasePage):
    # ── 元素定位器 ─────────────────────────────────────────────────────────────
    CAMERA_BUTTON = L.accessibility_id("upload_sheet_camera_button", "上传弹窗拍照按钮")
    CAMERA_TEXT = L.ios_text("拍照", "上传弹窗拍照文案")
    GALLERY_BUTTON = L.accessibility_id("upload_sheet_gallery_button", "上传弹窗相册按钮")
    GALLERY_TEXT = L.ios_text("从相册中选择", "上传弹窗相册文案")
    CANCEL_BUTTON = L.accessibility_id("upload_sheet_cancel_button", "上传弹窗取消按钮")
    CANCEL_TEXT = L.ios_text("取消", "上传弹窗取消文案")

    # ── 页面操作 ───────────────────────────────────────────────────────────────
    def choose_gallery(self) -> None:
        self._tap_first_visible((self.GALLERY_BUTTON, self.GALLERY_TEXT), timeout=10)

    def choose_camera(self) -> None:
        self._tap_first_visible((self.CAMERA_BUTTON, self.CAMERA_TEXT), timeout=10)

    def cancel(self) -> None:
        self._tap_first_visible((self.CANCEL_BUTTON, self.CANCEL_TEXT), timeout=10)

    # ── 内部辅助方法 ───────────────────────────────────────────────────────────
    def _tap_first_visible(self, locators: tuple[Locator, ...], timeout: int = 10) -> None:
        # 非最后一个候选项用短超时探测，避免第一个 locator 不存在时白等 timeout 秒
        probe = min(timeout, 3)
        last_error: Exception | None = None
        for i, locator in enumerate(locators):
            t = timeout if i == len(locators) - 1 else probe
            try:
                self.tap_element(locator, timeout=t)
                return
            except (TimeoutException, WebDriverException) as error:
                last_error = error
        raise AssertionError(f"Expected visible upload action: {locators[0].description}") from last_error
