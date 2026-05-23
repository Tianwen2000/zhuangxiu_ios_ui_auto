# 首页侧滑抽屉页面对象：点击首页左上角菜单按钮后弹出
# 包含：反馈、隐私政策、用户协议、分享 App、清空作品数据等入口

from core.base_page import BasePage
from core.locator import L


class HomeDrawerPage(BasePage):
    # ── 元素定位器 ─────────────────────────────────────────────────────────────
    FEEDBACK = L.accessibility_id("home_drawer_feedback", "首页抽屉-反馈与意见")
    PRIVACY_POLICY = L.accessibility_id("home_drawer_privacy_policy", "首页抽屉-隐私政策")
    USER_AGREEMENT = L.accessibility_id("home_drawer_user_agreement", "首页抽屉-用户协议")
    SHARE_APP = L.accessibility_id("home_drawer_share_app", "首页抽屉-分享App")
    CLEAR_WORKS = L.accessibility_id("home_drawer_clear_works", "首页抽屉-清空作品数据")
    CLEAR_WORKS_EMPTY_TOAST = L.ios_text_contains("暂无作品数据", "首页抽屉-暂无作品数据提示")
    CLEAR_WORKS_CONFIRM_TITLE = L.ios_text("清空作品数据", "首页抽屉-清空作品确认标题")

    # ── 页面断言 ───────────────────────────────────────────────────────────────
    def assert_loaded(self) -> None:
        self.assertions.assert_visible(self.FEEDBACK, timeout=10)

    def assert_empty_clear_guard(self) -> None:
        # 断言「暂无作品数据」Toast 可见，验证在没有作品时点击清空的保护逻辑
        self.assertions.assert_visible(self.CLEAR_WORKS_EMPTY_TOAST, timeout=10)

    def is_clear_confirm_visible(self) -> bool:
        # 检查清空确认弹窗是否出现（有作品时点击清空会弹出确认对话框）
        return self.is_visible(self.CLEAR_WORKS_CONFIRM_TITLE, timeout=5)

    # ── 页面操作 ───────────────────────────────────────────────────────────────
    def open_feedback(self) -> None:
        self.tap(self.FEEDBACK)

    def open_privacy_policy(self) -> None:
        self.tap(self.PRIVACY_POLICY)

    def open_user_agreement(self) -> None:
        self.tap(self.USER_AGREEMENT)

    def open_share_app(self) -> None:
        self.tap(self.SHARE_APP)

    def open_clear_works(self) -> None:
        self.tap(self.CLEAR_WORKS)
