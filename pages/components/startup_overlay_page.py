# 启动遮罩页组件：管理 App 启动时可能出现的各类营销/引导弹窗
# 包括：引导订阅弹窗、新人好礼弹窗、首周特惠弹窗
# 各方法均为幂等操作，弹窗不存在时静默跳过，返回 False

from core.base_page import BasePage
from core.locator import L


class StartupOverlayPage(BasePage):
    # ── 元素定位器 ─────────────────────────────────────────────────────────────
    ONBOARDING_SUBSCRIPTION_CLOSE = L.accessibility_id(
        "onboarding_subscription_close_button",
        "引导订阅关闭按钮",
    )
    NEW_USER_BONUS_CTA = L.accessibility_id(
        "new_user_bonus_cta",
        "新人好礼立即体验按钮",
    )
    NEW_USER_BONUS_TITLE = L.accessibility_id(
        "new_user_bonus_title",
        "新人好礼标题",
    )
    FIRST_WEEK_DISMISS = L.accessibility_id(
        "first_week_discount_dismiss_button",
        "首周特惠暂时不了按钮",
    )
    FIRST_WEEK_SUBSCRIBE = L.accessibility_id(
        "first_week_discount_continue_button",
        "首周特惠立即订阅按钮",
    )

    # ── 弹窗关闭操作（出现即关闭，已关闭或未出现则跳过）─────────────────────

    def dismiss_onboarding_subscription_if_present(self) -> bool:
        if not self.click_if_visible(self.ONBOARDING_SUBSCRIPTION_CLOSE, timeout=3):
            return False
        self.wait_gone(self.ONBOARDING_SUBSCRIPTION_CLOSE, timeout=10)
        return True

    def dismiss_new_user_bonus_if_present(self) -> bool:
        # 新人好礼弹窗需先确认出现（CTA 或 Title 任意一个可见），再点击 CTA 关闭
        if not (
            self.is_visible(self.NEW_USER_BONUS_CTA, timeout=3)
            or self.is_visible(self.NEW_USER_BONUS_TITLE, timeout=3)
        ):
            return False
        self.tap(self.NEW_USER_BONUS_CTA, timeout=5)
        self.wait_gone(self.NEW_USER_BONUS_CTA, timeout=10)
        return True

    def dismiss_first_week_discount_if_present(self) -> bool:
        if not self.click_if_visible(self.FIRST_WEEK_DISMISS, timeout=3):
            return False
        self.wait_gone(self.FIRST_WEEK_DISMISS, timeout=10)
        return True
