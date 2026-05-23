from __future__ import annotations

# 封装 Appium 元素断言逻辑，供所有 Page Object 通过 self.assertions 统一调用
# 断言失败时抛出 AssertionError，由 pytest 捕获并标记用例失败


class AppAssertions:
    def __init__(self, page):
        self.page = page

    # ── 可见性断言 ─────────────────────────────────────────────────────────────
    def assert_visible(self, locator, timeout: int | None = None, message: str | None = None) -> None:
        if not self.page.is_visible(locator, timeout=timeout):
            raise AssertionError(message or f"Expected visible element: {locator.description}")

    # ── 文本内容断言（读取 text / label / value 属性，任意匹配即通过）─────────
    def assert_text_contains(self, locator, expected: str, timeout: int | None = None) -> None:
        element = self.page.wait_visible(locator, timeout=timeout)
        actual = (element.text or element.get_attribute("label") or element.get_attribute("value") or "").strip()
        if expected not in actual:
            raise AssertionError(f"Expected '{expected}' in '{actual}'")
