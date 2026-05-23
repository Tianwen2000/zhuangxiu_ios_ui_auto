from selenium.common.exceptions import TimeoutException, WebDriverException

# 室内设计页面对象：管理「选择房间照片 → 选择风格 → 选择模式 → 开始创作」的完整流程
# complete_creation_submission_flow() 串联全部步骤，供 TestExecutor 直接调用

from core.base_page import BasePage
from core.locator import L


class InteriorDesignPage(BasePage):
    # ── 元素定位器 ─────────────────────────────────────────────────────────────
    TITLE = L.accessibility_id("interior_design_page_title", "室内设计页标题")
    BACK_BUTTON = L.accessibility_id("interior_design_back_button", "室内设计页返回按钮")
    EXIT_BUTTON = L.ios_text("退出", "室内设计页退出按钮")
    ROOM_LABEL = L.accessibility_id("room_upload_selected_room_label", "室内设计页当前房型")
    ROOM_CHANGE_BUTTON = L.accessibility_id("room_upload_change_room_type_button", "室内设计页更换房型按钮")
    UPLOAD_BOX = L.accessibility_id("room_upload_empty_box", "室内设计页上传区域")
    ROOM_PREVIEW = L.accessibility_id("room_upload_image_preview", "室内设计页房间图预览")
    ROOM_UPLOADING = L.accessibility_id("room_upload_image_uploading", "室内设计页房间图上传中")
    CONTINUE_BUTTON = L.accessibility_id("interior_design_continue_button", "室内设计页继续按钮")
    STYLE_STEP_TITLE = L.accessibility_id("interior_design_style_step_title", "室内设计页装修风格步骤标题")
    STYLE_STEP_TITLE_TEXT = L.ios_text("选择装修风格", "室内设计页装修风格步骤标题")
    MODERN_SIMPLE_STYLE = L.ios_text_contains("现代简约", "室内设计页现代简约风格")
    FIRST_STYLE_CARD = L.accessibility_id("interior_design_style_card_0", "室内设计页第一个装修风格")
    MODE_STEP_TITLE = L.accessibility_id("interior_design_mode_step_title", "室内设计页设计模式步骤标题")
    MODE_STEP_TITLE_TEXT = L.ios_text("选择设计模式", "室内设计页设计模式步骤标题")
    PRESERVE_STRUCTURE_MODE = L.accessibility_id("interior_design_mode_preserve_structure", "室内设计页保留结构模式")
    PRESERVE_STRUCTURE_MODE_TEXT = L.ios_text("保留结构", "室内设计页保留结构模式")

    # ── 页面断言 ───────────────────────────────────────────────────────────────
    def assert_loaded(self) -> None:
        self.assertions.assert_visible(self.TITLE, timeout=20)
        self.assertions.assert_visible(self.ROOM_LABEL, timeout=20)

    def assert_waiting_for_upload(self) -> None:
        self.assertions.assert_visible(self.UPLOAD_BOX, timeout=10)

    def assert_room_photo_selected(self) -> None:
        self.assertions.assert_visible(self.ROOM_PREVIEW, timeout=20)

    def assert_style_step_loaded(self) -> None:
        if self.is_visible(self.STYLE_STEP_TITLE, timeout=3):
            return
        self.assertions.assert_visible(self.STYLE_STEP_TITLE_TEXT, timeout=5)

    def assert_mode_step_loaded(self) -> None:
        if self.is_visible(self.MODE_STEP_TITLE, timeout=3):
            return
        self.assertions.assert_visible(self.MODE_STEP_TITLE_TEXT, timeout=5)

    # ── 页面操作 ───────────────────────────────────────────────────────────────
    def current_room_type(self) -> str:
        return self.get_text(self.ROOM_LABEL, timeout=10)

    def choose_room_photo_from_gallery(self, upload_action_sheet, photo_picker_page) -> None:
        # 点击上传区 → 弹出 ActionSheet → 选相册 → 在相册中选第一张 → 等待上传完成
        self.tap(self.UPLOAD_BOX, timeout=10)
        upload_action_sheet.choose_gallery()
        photo_picker_page.choose_first_photo()
        self.wait_room_ready_to_continue()

    def wait_room_ready_to_continue(self, timeout: int = 60) -> None:
        # 等待图片上传完成且继续按钮可点击（上传中状态消失 + 按钮变为可用）
        self.wait_room_upload_finished(timeout=timeout)
        self.wait_clickable(self.CONTINUE_BUTTON, timeout=timeout)

    def wait_room_upload_finished(self, timeout: int = 60) -> None:
        # 等待上传进度元素消失，表示图片已上传到服务器
        self.wait_gone(self.ROOM_UPLOADING, timeout=timeout)

    def tap_continue(self) -> None:
        self.tap(self.CONTINUE_BUTTON, timeout=30)

    def continue_to_style_step(self) -> None:
        self.wait_room_ready_to_continue()
        self.tap_continue()
        self.assert_style_step_loaded()

    def select_modern_simple_style(self) -> None:
        self.assert_style_step_loaded()
        # 优先选「现代简约」；找不到时选第一个风格卡片作为兜底
        if self._tap_if_present(self.MODERN_SIMPLE_STYLE, timeout=10):
            self.wait_clickable(self.CONTINUE_BUTTON, timeout=10)
            return
        self.tap_element(self.FIRST_STYLE_CARD, timeout=20)
        self.wait_clickable(self.CONTINUE_BUTTON, timeout=10)

    def continue_to_mode_step(self) -> None:
        self.tap_continue()
        self.assert_mode_step_loaded()

    def select_preserve_structure_mode(self) -> None:
        self.assert_mode_step_loaded()
        # 依次尝试 accessibility_id、文案、坐标点击三种方式选择「保留结构」模式
        if not self._tap_if_present(self.PRESERVE_STRUCTURE_MODE, timeout=3):
            if not self._tap_if_present(self.PRESERVE_STRUCTURE_MODE_TEXT, timeout=3):
                self.logger.info("Tap first design mode card fallback")
                self.tap_screen_percent(0.5, 0.34)
        self.wait_clickable(self.CONTINUE_BUTTON, timeout=10)

    def tap_start_creation(self) -> None:
        self.tap_continue()

    def complete_creation_submission_flow(self) -> None:
        # 完整创作提交流程：风格步骤 → 模式步骤 → 开始创作
        self.continue_to_style_step()
        self.select_modern_simple_style()
        self.continue_to_mode_step()
        self.select_preserve_structure_mode()
        self.tap_start_creation()

    # ── 内部辅助方法 ───────────────────────────────────────────────────────────
    def go_back_to_previous_page(self) -> None:
        self.tap(self.BACK_BUTTON)

    def tap_exit(self) -> None:
        self.tap(self.EXIT_BUTTON)

    def _tap_if_present(self, locator, timeout: int = 3) -> bool:
        try:
            self.tap_element(locator, timeout=timeout)
        except (TimeoutException, WebDriverException):
            return False
        return True
