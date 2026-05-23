# 新用户引导页页面对象：App 首次安装后展示，引导用户了解核心功能
# 支持逐步「继续」或直接「跳过」两种通过方式，对应不同冒烟用例场景

from core.base_page import BasePage
from core.locator import L


class OnboardingPage(BasePage):
    # ── 元素定位器 ─────────────────────────────────────────────────────────────
    SKIP_BUTTON = L.accessibility_id("onboarding_skip_button", "引导页跳过按钮")
    # 继续按钮和标题使用 BEGINSWITH 前缀匹配，兼容多步引导页的动态 ID
    CONTINUE_BUTTON = L.ios_predicate(
        'name BEGINSWITH "onboarding_continue_button_"',
        "引导页继续按钮",
    )
    TITLE = L.ios_predicate(
        'name BEGINSWITH "onboarding_title_"',
        "引导页标题",
    )

    # ── 页面断言 ───────────────────────────────────────────────────────────────
    def assert_loaded(self) -> None:
        self.assertions.assert_visible(self.SKIP_BUTTON, timeout=10)
        self.assertions.assert_visible(self.TITLE, timeout=10)

    # ── 页面操作 ───────────────────────────────────────────────────────────────
    def skip_if_present(self) -> bool:
        # 跳过按钮可见时点击并等待其消失，确认引导页已关闭
        if not self.click_if_visible(self.SKIP_BUTTON, timeout=5):
            return False
        self.wait_gone(self.SKIP_BUTTON, timeout=10)
        return True

    def tap_continue_if_present(self) -> bool:
        # 当前步「继续」按钮可见时点击，返回 True；用于循环逐步通过引导页
        return self.click_if_visible(self.CONTINUE_BUTTON, timeout=5)

    def continue_steps(self, count: int = 1) -> None:
        # 连续点击「继续」指定次数，适合已知引导页步骤数时使用
        for _ in range(count):
            self.tap(self.CONTINUE_BUTTON, timeout=10)
