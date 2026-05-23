# 变换风格页面对象：允许用户上传参考图和房间图，AI 将房间变换为指定风格
# 参考图和房间图各有独立的上传区，选图流程与室内设计页一致

from selenium.common.exceptions import TimeoutException

from core.base_page import BasePage
from core.locator import L


class StyleTransformPage(BasePage):
    # ── 元素定位器 ─────────────────────────────────────────────────────────────
    TITLE = L.accessibility_id("style_transform_page_title", "变换风格页标题")
    BACK_BUTTON = L.accessibility_id("style_transform_back_button", "变换风格页返回按钮")
    EXIT_BUTTON = L.ios_text("退出", "变换风格页退出按钮")
    CONTINUE_BUTTON = L.accessibility_id("style_transform_continue_button", "变换风格页继续按钮")
    REFERENCE_UPLOAD_BOX = L.accessibility_id("style_transform_reference_upload_box", "变换风格页参考图上传区")
    REFERENCE_PREVIEW = L.accessibility_id("style_transform_reference_preview", "变换风格页参考图预览")
    ROOM_UPLOAD_BOX = L.accessibility_id("room_upload_empty_box", "变换风格页房间图上传区")
    ROOM_PREVIEW = L.accessibility_id("room_upload_image_preview", "变换风格页房间图预览")
    ROOM_UPLOADING = L.accessibility_id("room_upload_image_uploading", "变换风格页房间图上传中")
    # 步骤2房间图上传成功后，预览图上会显示「重新上传」文案，作为 accessibility_id 不匹配时的兜底检测
    _ROOM_REUPLOAD = L.ios_text("重新上传", "变换风格步骤2房间图上传完成标识")

    # ── 页面断言 ───────────────────────────────────────────────────────────────
    def assert_loaded(self) -> None:
        self.assertions.assert_visible(self.TITLE, timeout=10)

    def assert_waiting_for_reference(self) -> None:
        self.assertions.assert_visible(self.REFERENCE_UPLOAD_BOX, timeout=10)

    def assert_reference_prefilled(self, timeout: int = 30) -> None:
        # 参考图选取成功后预览区出现，替代上传区
        if self.is_visible(self.REFERENCE_PREVIEW, timeout=timeout):
            return
        try:
            self.wait_clickable(self.CONTINUE_BUTTON, timeout=2)
            return
        except TimeoutException:
            pass
        raise AssertionError("Expected visible element: 变换风格页参考图预览")

    # ── 页面操作 ───────────────────────────────────────────────────────────────
    def choose_reference_photo_from_gallery(self, upload_action_sheet, photo_picker_page) -> None:
        # 上传参考风格图
        for attempt in range(2):
            self.tap(self.REFERENCE_UPLOAD_BOX, timeout=10)
            upload_action_sheet.choose_gallery()
            photo_picker_page.choose_first_photo()
            try:
                self.assert_reference_prefilled(timeout=30)
                return
            except AssertionError:
                if attempt == 1:
                    raise
                self.logger.info("Reference preview not visible after gallery selection, retry once")

    def choose_room_photo_from_gallery(self, upload_action_sheet, photo_picker_page) -> None:
        # 上传待变换的房间图
        self.tap(self.ROOM_UPLOAD_BOX, timeout=10)
        upload_action_sheet.choose_gallery()
        photo_picker_page.choose_first_photo()
        # 优先 accessibility_id；步骤2与步骤1使用不同组件时 ID 可能不匹配，降级到「重新上传」文案检测
        if not self.is_present(self.ROOM_PREVIEW, timeout=30):
            self.assertions.assert_visible(self._ROOM_REUPLOAD, timeout=30)

    def wait_room_upload_finished(self, timeout: int = 60) -> None:
        # 等待房间图上传进度元素消失
        self.wait_gone(self.ROOM_UPLOADING, timeout=timeout)

    def wait_ready_to_continue(self, timeout: int = 60) -> None:
        # 两张图均上传后继续按钮变为可点击状态
        self.wait_room_upload_finished(timeout=timeout)
        self.wait_clickable(self.CONTINUE_BUTTON, timeout=timeout)

    def tap_continue(self) -> None:
        self.tap(self.CONTINUE_BUTTON, timeout=30)

    def go_back_to_previous_page(self) -> None:
        self.tap(self.BACK_BUTTON)

    def tap_exit(self) -> None:
        self.tap(self.EXIT_BUTTON)
