# 底部主 Tab 栏页面对象：管理首页、灵感、我的作品三个 Tab 的切换与状态验证
# 每个 Tab 均有 accessibility_id 主定位器和文案兜底定位器，兼容未打 ID 的包

from core.base_page import BasePage
from core.locator import L


class MainTabPage(BasePage):
    # ── 元素定位器 ─────────────────────────────────────────────────────────────
    HOME_TAB = L.accessibility_id("main_tab_home", "首页 Tab")
    HOME_TAB_TEXT = L.ios_text("首页", "首页 Tab 文本")
    INSPIRATION_TAB = L.accessibility_id("main_tab_inspiration", "灵感 Tab")
    INSPIRATION_TAB_TEXT = L.ios_text("灵感", "灵感 Tab 文本")
    MY_WORKS_TAB = L.accessibility_id("main_tab_my_works", "我的 Tab")
    MY_WORKS_TAB_TEXT = L.ios_text("我的作品", "我的 Tab 文本")

    # ── 内部辅助方法 ───────────────────────────────────────────────────────────
    def _assert_tab_visible(self, primary, fallback) -> None:
        # 优先用 accessibility_id 断言，不可见时降级到文案定位器
        if self.is_visible(primary, timeout=5):
            return
        self.assertions.assert_visible(fallback, timeout=5)

    def _tap_tab(self, primary, fallback) -> None:
        if self.is_visible(primary, timeout=3):
            self.tap(primary)
            return
        self.tap(fallback)

    # ── 页面断言 ───────────────────────────────────────────────────────────────
    def assert_loaded(self) -> None:
        # 三个 Tab 全部可见才认为 Tab 栏已加载
        self._assert_tab_visible(self.HOME_TAB, self.HOME_TAB_TEXT)
        self._assert_tab_visible(self.INSPIRATION_TAB, self.INSPIRATION_TAB_TEXT)
        self._assert_tab_visible(self.MY_WORKS_TAB, self.MY_WORKS_TAB_TEXT)

    # ── 页面操作 ───────────────────────────────────────────────────────────────
    def go_home(self) -> None:
        self._tap_tab(self.HOME_TAB, self.HOME_TAB_TEXT)

    def go_inspiration(self) -> None:
        self._tap_tab(self.INSPIRATION_TAB, self.INSPIRATION_TAB_TEXT)

    def go_my_works(self) -> None:
        self._tap_tab(self.MY_WORKS_TAB, self.MY_WORKS_TAB_TEXT)
