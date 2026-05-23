# 法律文件页面对象：展示隐私政策和用户服务协议的 WebView 页面

from core.base_page import BasePage
from core.locator import L


class LegalPage(BasePage):
    # ── 元素定位器 ─────────────────────────────────────────────────────────────
    BACK_BUTTON = L.accessibility_id("legal_back_button", "协议页返回按钮")
    TITLE = L.accessibility_id("legal_page_title", "协议页标题")
    PRIVACY_TITLE = L.ios_text("隐私政策", "隐私政策页标题")
    USER_AGREEMENT_TITLE = L.ios_text("用户服务协议", "用户协议页标题")

    # ── 页面断言 ───────────────────────────────────────────────────────────────
    def assert_privacy_policy_opened(self) -> None:
        # 同时断言通用页面标题和「隐私政策」文案，确认打开的是正确的文件
        self.assertions.assert_visible(self.TITLE, timeout=15)
        self.assertions.assert_visible(self.PRIVACY_TITLE, timeout=15)

    def assert_user_agreement_opened(self) -> None:
        self.assertions.assert_visible(self.TITLE, timeout=15)
        self.assertions.assert_visible(self.USER_AGREEMENT_TITLE, timeout=15)

    # ── 页面操作 ───────────────────────────────────────────────────────────────
    def go_back(self) -> None:
        self.tap(self.BACK_BUTTON, timeout=10)
