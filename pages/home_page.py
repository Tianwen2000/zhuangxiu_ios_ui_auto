# 首页页面对象：管理首页 Banner、功能卡片（变换风格/更换软装/清除物品）的定位与操作
# _assert_visible_with_fallback / _tap_with_fallback 均先尝试 accessibility_id，
# 不可见时自动降级到文案定位器，兼容未打 ID 的 App 包版本

from core.base_page import BasePage
from core.locator import L


class HomePage(BasePage):
    # ── 元素定位器 ─────────────────────────────────────────────────────────────
    MENU_BUTTON = L.accessibility_id("home_menu_button", "首页菜单按钮")
    MENU_BUTTON_TEXT = L.ios_text("首页", "首页标题文本")
    ANY_BANNER_ITEM = L.ios_predicate(
        'name BEGINSWITH "home_banner_item_"',
        "首页当前 Banner 卡片",
    )
    BANNER_TITLE_TEXT = L.ios_text_contains("室内设计", "首页 Banner 标题文本")
    STYLE_TRANSFORM_CARD = L.accessibility_id("home_feature_style_transform", "首页功能卡片-变换风格")
    STYLE_TRANSFORM_CARD_TEXT = L.ios_text_contains("变换风格", "首页功能卡片-变换风格文本")
    FURNITURE_REPLACE_CARD = L.accessibility_id("home_feature_furniture_replace", "首页功能卡片-更换软装")
    FURNITURE_REPLACE_CARD_TEXT = L.ios_text_contains("更换软装", "首页功能卡片-更换软装文本")
    ITEM_CLEAR_CARD = L.accessibility_id("home_feature_item_clear", "首页功能卡片-清除物品")
    ITEM_CLEAR_CARD_TEXT = L.ios_text_contains("清除物品", "首页功能卡片-清除物品文本")

    # ── 内部辅助方法 ───────────────────────────────────────────────────────────
    def _assert_visible_with_fallback(self, primary, fallback, timeout: int = 10) -> None:
        if self.is_visible(primary, timeout=5):
            return
        self.assertions.assert_visible(fallback, timeout=timeout)

    def _tap_with_fallback(self, primary, fallback) -> None:
        if self.is_visible(primary, timeout=3):
            self.tap(primary)
            return
        self.tap(fallback)

    # ── 页面断言 ───────────────────────────────────────────────────────────────
    def assert_loaded(self) -> None:
        # 菜单按钮和前两个功能卡片可见即认为首页已加载
        self._assert_visible_with_fallback(self.MENU_BUTTON, self.MENU_BUTTON_TEXT)
        self._assert_visible_with_fallback(
            self.STYLE_TRANSFORM_CARD,
            self.STYLE_TRANSFORM_CARD_TEXT,
        )
        self._assert_visible_with_fallback(
            self.FURNITURE_REPLACE_CARD,
            self.FURNITURE_REPLACE_CARD_TEXT,
        )

    # ── 页面操作 ───────────────────────────────────────────────────────────────
    def open_menu(self) -> None:
        self.tap(self.MENU_BUTTON)

    def open_first_banner(self) -> None:
        # Banner 加载较慢，给予 15s 超时；通过屏幕百分比坐标点击，避免 Banner 元素遮挡问题
        self._assert_visible_with_fallback(self.ANY_BANNER_ITEM, self.BANNER_TITLE_TEXT, timeout=15)
        self.tap_screen_percent(0.5, 0.14)

    def open_style_transform(self) -> None:
        self._tap_with_fallback(self.STYLE_TRANSFORM_CARD, self.STYLE_TRANSFORM_CARD_TEXT)

    def open_furniture_replace(self) -> None:
        self._tap_with_fallback(self.FURNITURE_REPLACE_CARD, self.FURNITURE_REPLACE_CARD_TEXT)

    def open_item_clear(self) -> None:
        # 清除物品卡片在小屏设备上可能被折叠到屏幕下方，需要先上滑再点击
        element = self.wait_visible(self.ITEM_CLEAR_CARD, timeout=10)
        if element.rect["y"] > 700:
            self.swipe("up")
        self.tap_element(self.ITEM_CLEAR_CARD, x_ratio=0.5, y_ratio=0.5, timeout=10)
