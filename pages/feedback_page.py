# 反馈页面对象：用户提交问题反馈的表单页面
# 包含问题描述输入、邮箱输入、添加图片和提交功能

from core.base_page import BasePage
from core.locator import L


class FeedbackPage(BasePage):
    # ── 元素定位器 ─────────────────────────────────────────────────────────────
    TITLE = L.accessibility_id("feedback_page_title", "反馈页标题")
    BACK_BUTTON = L.accessibility_id("feedback_back_button", "反馈页返回按钮")
    SUBMIT_BUTTON = L.accessibility_id("feedback_submit_button", "反馈页提交按钮")
    SUBMIT_DISABLED_LABEL = L.ios_text("提交", "反馈页提交文案")   # 未填写邮箱时显示
    SUBMIT_READY_LABEL = L.ios_text("继续", "反馈页继续文案")      # 邮箱填写完成后显示
    EMAIL_FIELD = L.accessibility_id("feedback_email_input", "反馈页邮箱输入框")
    DESCRIPTION_FIELD = L.accessibility_id("feedback_description_input", "反馈页问题描述输入框")
    ADD_IMAGE_BUTTON = L.accessibility_id("feedback_add_image_button", "反馈页添加图片按钮")

    # ── 页面断言 ───────────────────────────────────────────────────────────────
    def assert_loaded(self) -> None:
        self.assertions.assert_visible(self.TITLE, timeout=10)

    def assert_submit_disabled(self) -> None:
        # 邮箱为空时按钮显示「提交」文案（不可用状态）
        self.assertions.assert_visible(self.SUBMIT_DISABLED_LABEL, timeout=5)

    def assert_submit_ready(self) -> None:
        # 邮箱填写后按钮变为「继续」（可提交状态）
        self.assertions.assert_visible(self.SUBMIT_READY_LABEL, timeout=5)

    # ── 页面操作 ───────────────────────────────────────────────────────────────
    def input_description(self, text: str) -> None:
        self.enter_text(self.DESCRIPTION_FIELD, text)
        self.hide_keyboard()

    def input_email(self, email: str) -> None:
        self.enter_text(self.EMAIL_FIELD, email)
        self.hide_keyboard()

    def tap_submit(self) -> None:
        self.tap(self.SUBMIT_BUTTON)

    def go_back(self) -> None:
        self.tap(self.BACK_BUTTON)

    def description_value(self) -> str:
        return self.driver.page_source

    def email_value(self) -> str:
        return self.driver.page_source
