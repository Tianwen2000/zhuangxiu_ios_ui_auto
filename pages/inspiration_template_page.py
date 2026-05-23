from __future__ import annotations

# 灵感模板详情页：点击灵感列表中的模板卡片后进入，展示大图预览和「使用模板」入口
# 对非会员用户：点击「使用模板」后会触发订阅墙跳转至订阅页

from selenium.common.exceptions import TimeoutException, WebDriverException

from core.base_page import BasePage
from core.locator import L, Locator


class InspirationTemplatePage(BasePage):
    # ── 元素定位器 ─────────────────────────────────────────────────────────────

    # 模板详情页标题/容器（用于判断是否已进入详情页）
    DETAIL_CONTAINER = L.accessibility_id(
        "inspiration_template_detail_title",
        "灵感模板详情页标题",
    )

    # 「使用模板」主 CTA 按钮（accessibility_id 主定位器）
    USE_BUTTON = L.accessibility_id(
        "inspiration_template_detail_use_button",
        "灵感模板使用按钮",
    )

    # 文案兜底定位器（覆盖不同版本或文案变体）
    _USE_TEXTS = (
        L.ios_text("使用模板", "灵感模板使用按钮-使用模板"),
        L.ios_text("立即使用", "灵感模板使用按钮-立即使用"),
        L.ios_text_contains("开始创作", "灵感模板使用按钮-开始创作"),
        L.ios_text_contains("立即创作", "灵感模板使用按钮-立即创作"),
        L.ios_text_contains("使用此模板", "灵感模板使用按钮-使用此模板"),
        L.ios_text("Use Template", "Inspiration template use button"),
    )

    # ── 页面断言 ───────────────────────────────────────────────────────────────

    def is_on_detail_page(self, timeout: int = 5) -> bool:
        # 判断是否已进入模板详情页（部分实现可能跳过详情直接到创作页）
        return self.is_visible(self.DETAIL_CONTAINER, timeout=timeout)

    # ── 页面操作 ───────────────────────────────────────────────────────────────

    def tap_use_template(self) -> None:
        # 先尝试 accessibility_id 定位；失败则依次尝试各文案兜底
        if self._tap_if_present(self.USE_BUTTON, timeout=5):
            return
        for locator in self._USE_TEXTS:
            if self._tap_if_present(locator, timeout=3):
                return
        raise AssertionError(
            "Expected 'use template' CTA on inspiration template detail page, "
            "but none of the known locators were visible"
        )

    # ── 内部辅助方法 ───────────────────────────────────────────────────────────

    def _tap_if_present(self, locator: Locator, timeout: int = 3) -> bool:
        try:
            self.tap_element(locator, timeout=timeout)
        except (TimeoutException, WebDriverException):
            return False
        return True
