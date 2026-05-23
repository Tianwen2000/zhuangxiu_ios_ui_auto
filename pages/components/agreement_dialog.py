# 用户协议弹窗组件：App 首次启动或重装后弹出，需同意后才能进入主界面
# agree_if_present / decline_if_present 均为幂等操作，弹窗不存在时静默跳过

from core.base_page import BasePage
from core.locator import L


class AgreementDialog(BasePage):
    # ── 元素定位器 ─────────────────────────────────────────────────────────────
    TITLE = L.accessibility_id("agreement_dialog_title", "协议弹窗标题")
    AGREE_BUTTON = L.accessibility_id("agreement_accept_button", "协议同意按钮")
    DECLINE_BUTTON = L.accessibility_id("agreement_decline_button", "协议拒绝按钮")

    # ── 页面操作 ───────────────────────────────────────────────────────────────
    def agree_if_present(self) -> bool:
        # 弹窗存在时点击同意并返回 True；不存在时返回 False，不影响后续流程
        return self.click_if_visible(self.AGREE_BUTTON, timeout=5)

    def decline_if_present(self) -> bool:
        return self.click_if_visible(self.DECLINE_BUTTON, timeout=5)

    # ── 页面断言 ───────────────────────────────────────────────────────────────
    def assert_loaded(self) -> None:
        self.assertions.assert_visible(self.TITLE, timeout=10)
