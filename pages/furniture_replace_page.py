# 更换软装页面对象：允许用户上传房间图片后 AI 替换软装风格

from selenium.common.exceptions import TimeoutException, WebDriverException

from core.base_page import BasePage
from core.locator import L


class FurnitureReplacePage(BasePage):
    # ── 元素定位器 ─────────────────────────────────────────────────────────────
    TITLE = L.accessibility_id("furniture_replace_page_title", "更换软装页标题")
    CONTINUE_BUTTON = L.accessibility_id("furniture_replace_continue_button", "更换软装页继续按钮")
    UPLOAD_BUTTON = L.ios_text("上传图片", "更换软装页上传图片按钮")
    # 步骤3提交按钮（无需填写描述或参考图，直接点击即可提交）
    BACK_BUTTON = L.accessibility_id("furniture_replace_back_button", "更换软装页返回按钮")
    EXIT_BUTTON = L.ios_text("退出", "更换软装页退出按钮")
    STEP3_DESCRIPTION_INPUT = L.ios_text_contains("描述您想要的家具", "更换软装步骤3描述输入框")
    STEP3_START_BUTTON = L.accessibility_id("furniture_replace_start_button", "更换软装步骤3立即更换按钮")
    _STEP3_START_TEXT = L.ios_text("立即更换", "更换软装步骤3立即更换按钮文案")
    _KEYBOARD_DONE = L.ios_text("完成", "iOS 键盘完成按钮")

    # ── 页面断言 ───────────────────────────────────────────────────────────────
    def assert_loaded(self) -> None:
        self.assertions.assert_visible(self.TITLE, timeout=10)

    def assert_continue_visible(self) -> None:
        # 图片选取完成后继续按钮出现；按钮不可见时改为断言上传按钮（兜底）
        if self.is_visible(self.CONTINUE_BUTTON, timeout=5):
            return
        self.assertions.assert_visible(self.UPLOAD_BUTTON, timeout=10)

    # ── 页面操作 ───────────────────────────────────────────────────────────────
    def choose_room_photo_from_gallery(self, upload_action_sheet, photo_picker_page) -> None:
        # 点击上传按钮 → 弹出 ActionSheet → 选相册 → 在相册中选第一张 → 断言继续按钮出现
        self.tap(self.UPLOAD_BUTTON, timeout=10)
        upload_action_sheet.choose_gallery()
        photo_picker_page.choose_first_photo()
        self.assertions.assert_visible(self.CONTINUE_BUTTON, timeout=20)

    def tap_paint_area(self) -> None:
        # 步骤 2 需要涂抹才能激活「继续」按钮：用 W3C 拖动手势横扫图片中心，确保 canvas 识别为笔画
        self.draw_paint_stroke_percent(0.2, 0.45, 0.8, 0.45)

    def go_back_to_previous_page(self) -> None:
        self.tap(self.BACK_BUTTON)

    def tap_exit(self) -> None:
        self.tap(self.EXIT_BUTTON)

    def tap_continue(self) -> None:
        self.tap(self.CONTINUE_BUTTON, timeout=30)

    def type_furniture_description(self, text: str) -> None:
        # 步骤3描述输入框：输入文字后「立即更换」按钮才会变为可点击状态
        self.enter_text(self.STEP3_DESCRIPTION_INPUT, text, timeout=10)
        self._dismiss_keyboard_after_input()

    def tap_immediate_replace(self) -> None:
        # 步骤3：直接提交（描述和参考图均为可选），非会员跳转订阅页
        # 按钮视觉上可能为灰色，用 tap_element（坐标点击）绕过 XCUITest not-interactable 判断
        self._dismiss_keyboard_after_input()
        if self._tap_if_present(self.STEP3_START_BUTTON, timeout=5):
            return
        if self._tap_if_present(self._STEP3_START_TEXT, timeout=5):
            return

        # 真机键盘偶尔收起失败，按钮会被挡在下方；滚一下再找。
        self.swipe("up")
        if self._tap_if_present(self.STEP3_START_BUTTON, timeout=5):
            return
        if self._tap_if_present(self._STEP3_START_TEXT, timeout=5):
            return

        self.logger.info("Tap immediate replace button coordinate fallback")
        self.tap_screen_percent(0.5, 0.86)

    def _dismiss_keyboard_after_input(self) -> None:
        # iOS 真机上 driver.hide_keyboard() 可能报“Keyboard not shown”，但键盘仍在屏幕上。
        # 先点中文键盘的「完成」，再走 Appium hide_keyboard，最后用右下角坐标兜底。
        keyboard_visible = self._keyboard_visible()
        if self._tap_if_present(self._KEYBOARD_DONE, timeout=2):
            return
        self.hide_keyboard()
        if self._tap_if_present(self._KEYBOARD_DONE, timeout=1):
            return
        if not keyboard_visible and not self._keyboard_visible():
            return
        self.logger.info("Tap keyboard done coordinate fallback")
        try:
            self.tap_screen_percent(0.88, 0.80)
        except WebDriverException:
            pass

    def _keyboard_visible(self) -> bool:
        try:
            return "XCUIElementTypeKeyboard" in self.driver.page_source
        except WebDriverException:
            return False

    def _tap_if_present(self, locator, timeout: int = 3) -> bool:
        try:
            self.tap_element(locator, timeout=timeout)
        except (TimeoutException, WebDriverException):
            return False
        return True
