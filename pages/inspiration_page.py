# 灵感页页面对象：展示 AI 生成的设计模板，支持按分类筛选和选取模板
# 内容可能为空（服务端未返回数据），assert_has_content_or_empty_state 兼容两种情况

from core.base_page import BasePage
from core.locator import L


class InspirationPage(BasePage):
    # ── 元素定位器 ─────────────────────────────────────────────────────────────
    TITLE = L.accessibility_id("inspiration_page_title", "灵感页标题")
    EMPTY_STATE = L.ios_text_contains("暂无灵感内容", "灵感页空态")
    REFRESH_BUTTON = L.accessibility_id("inspiration_refresh_button", "灵感页刷新按钮")
    # 模板卡片用前缀匹配，卡片 ID 由服务端动态下发
    ANY_TEMPLATE = L.ios_predicate('name BEGINSWITH "inspiration_template_"', "灵感模板卡片")

    # 分类标签（厨房），优先 accessibility_id，文案作为兜底
    KITCHEN_CATEGORY = L.accessibility_id("inspiration_category_kitchen", "灵感页厨房分类")
    _KITCHEN_CATEGORY_TEXT = L.ios_text("厨房", "灵感页厨房分类文案")

    # 动态定位器工厂（按索引或 ID 定位特定分类/模板）
    def category(self, index: int):
        return L.accessibility_id(f"inspiration_category_{index}", f"灵感分类 {index}")

    def template(self, template_id: int):
        return L.accessibility_id(f"inspiration_template_{template_id}", f"灵感模板 {template_id}")

    # ── 页面断言 ───────────────────────────────────────────────────────────────

    def assert_loaded(self) -> None:
        self.assertions.assert_visible(self.TITLE, timeout=10)

    def assert_has_content_or_empty_state(self) -> None:
        # 有模板卡片或空状态提示均视为正常，避免因服务端无数据导致用例误判失败
        if self.is_present(self.ANY_TEMPLATE, timeout=8):
            return
        if self.is_present(self.EMPTY_STATE, timeout=8):
            return
        raise AssertionError("Expected inspiration content or empty state to be present")

    # ── 页面操作 ───────────────────────────────────────────────────────────────

    def tap_category(self, index: int) -> None:
        self.tap(self.category(index), timeout=10)

    def tap_kitchen_category(self) -> None:
        # 优先 accessibility_id 定位「厨房」分类；不可见时降级到文案定位器
        if self.is_visible(self.KITCHEN_CATEGORY, timeout=3):
            self.tap(self.KITCHEN_CATEGORY)
        else:
            self.tap(self._KITCHEN_CATEGORY_TEXT, timeout=10)

    def tap_category_by_name(self, name: str) -> None:
        # 通用分类点击：按文案匹配，适用于厨房之外的其他分类
        locator = L.ios_text(name, f"灵感分类-{name}")
        self.tap(locator, timeout=10)

    def wait_templates_loaded(self, timeout: int = 15) -> None:
        # 等待模板卡片出现，用于分类切换后确认内容已刷新
        # 若超时未出现模板则检查空状态，两者均不出现才报错
        if self.is_present(self.ANY_TEMPLATE, timeout=timeout):
            return
        if self.is_present(self.EMPTY_STATE, timeout=3):
            return
        raise AssertionError("Inspiration templates did not load within timeout after category switch")

    def tap_first_template(self) -> None:
        # 查找所有模板卡片并点击第一个（不依赖具体 ID）
        elements = self.find_elements(self.ANY_TEMPLATE)
        if not elements:
            raise AssertionError("Expected at least one inspiration template card")
        elements[0].click()

    def swipe_up(self) -> None:
        self.swipe("up")
