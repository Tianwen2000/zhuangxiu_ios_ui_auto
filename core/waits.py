from __future__ import annotations

# 封装 Selenium WebDriverWait 四种等待条件，供 BasePage 调用
# timeout 为 None 时使用 Waits 初始化时传入的默认超时时长

from selenium.webdriver.support import expected_conditions as ec
from selenium.webdriver.support.ui import WebDriverWait

from core.locator import Locator


class Waits:
    def __init__(self, driver, timeout: int = 20):
        self.driver = driver
        self.timeout = timeout

    # ── 四种等待条件 ────────────────────────────────────────────────────────────

    # 等待元素在视口中可见（display 不为 none）
    def visible(self, locator: Locator, timeout: int | None = None):
        return WebDriverWait(self.driver, timeout or self.timeout).until(
            ec.visibility_of_element_located((locator.by, locator.value)),
            message=f"Element not visible: {locator.description}",
        )

    # 等待元素存在于 DOM 中（不要求可见）
    def present(self, locator: Locator, timeout: int | None = None):
        return WebDriverWait(self.driver, timeout or self.timeout).until(
            ec.presence_of_element_located((locator.by, locator.value)),
            message=f"Element not present: {locator.description}",
        )

    # 等待元素可点击（可见且 enabled）
    def clickable(self, locator: Locator, timeout: int | None = None):
        return WebDriverWait(self.driver, timeout or self.timeout).until(
            ec.element_to_be_clickable((locator.by, locator.value)),
            message=f"Element not clickable: {locator.description}",
        )

    # 等待元素从视口消失（用于确认弹窗/加载态已关闭）
    def gone(self, locator: Locator, timeout: int | None = None) -> bool:
        return WebDriverWait(self.driver, timeout or self.timeout).until(
            ec.invisibility_of_element_located((locator.by, locator.value)),
            message=f"Element still visible: {locator.description}",
        )
