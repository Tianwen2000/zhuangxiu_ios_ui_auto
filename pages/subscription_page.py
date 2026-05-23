# 订阅页页面对象：用户完成 AI 创作流程后展示，引导订阅会员
# assert_loaded 以订阅/购买按钮可见作为判断依据，该按钮固定显示在页面底部

from core.base_page import BasePage
from core.locator import L


class SubscriptionPage(BasePage):
    # ── 元素定位器（accessibility_id 主定位器）────────────────────────────────
    PAGE_TITLE = L.accessibility_id("subscription_page_title", "订阅页标题-焕境AI")
    SUBSCRIBE_BUTTON = L.accessibility_id("subscription_subscribe_button", "订阅页订阅/购买按钮")
    BACK_BUTTON = L.accessibility_id("subscription_back_button", "订阅页返回按钮")
    RESTORE_BUTTON = L.accessibility_id("subscription_restore_button", "订阅页恢复购买按钮")
    WEEKLY_CARD = L.accessibility_id("subscription_weekly_card", "订阅页周会员卡片")
    PERMANENT_CARD = L.accessibility_id("subscription_permanent_card", "订阅页永久会员卡片")

    # 文本兜底定位器（app 未重新打包时使用）
    _PAGE_TITLE_TEXT = L.ios_text("焕境AI", "订阅页标题文本-焕境AI")
    _SUBSCRIBE_TEXT_BUY = L.ios_text("立即购买", "订阅页购买按钮文本")
    _SUBSCRIBE_TEXT_SUB = L.ios_text("立即订阅", "订阅页订阅按钮文本")

    # ── 页面断言 ───────────────────────────────────────────────────────────────
    def assert_loaded(self) -> None:
        # 订阅按钮固定在底部，始终可见，作为页面加载的主要断言
        if not self._assert_subscribe_button_visible():
            raise AssertionError("订阅页未加载：订阅/购买按钮不可见")

    def _assert_subscribe_button_visible(self) -> bool:
        # 依次尝试 accessibility_id、「立即购买」、「立即订阅」三种定位方式
        if self.is_visible(self.SUBSCRIBE_BUTTON, timeout=10):
            return True
        if self.is_visible(self._SUBSCRIBE_TEXT_BUY, timeout=5):
            return True
        if self.is_visible(self._SUBSCRIBE_TEXT_SUB, timeout=5):
            return True
        return False

    # ── 页面操作 ───────────────────────────────────────────────────────────────
    def go_back(self) -> None:
        # 优先点击返回按钮，按钮不可见时降级到 driver.back()
        if not self.click_if_visible(self.BACK_BUTTON, timeout=5):
            self.driver.back()

    def dismiss_if_present(self) -> bool:
        # 订阅页以订阅按钮可见为特征；出现则点击返回退出，否则静默返回 False
        if not self.is_visible(self.SUBSCRIBE_BUTTON, timeout=3):
            return False
        self.go_back()
        return True
