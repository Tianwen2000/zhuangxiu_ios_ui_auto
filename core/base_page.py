from __future__ import annotations

# 所有 Page Object 的基类，封装 Appium driver 的通用操作
# 子类继承后无需直接操作 driver，通过 self.tap / self.wait_visible 等方法交互
# self.assertions 提供断言能力，self.logger 提供统一日志

from selenium.common.exceptions import TimeoutException

from core.assertions import AppAssertions
from core.constants import IOS_BUNDLE_ID
from core.locator import Locator
from core.waits import Waits
from core.logger import get_logger


class BasePage:
    def __init__(self, driver, config):
        self.driver = driver
        self.config = config
        self.waits = Waits(driver, timeout=config.explicit_wait_seconds)
        self.logger = get_logger(self.__class__.__name__, config.log_dir / "framework.log")
        self.assertions = AppAssertions(self)

    # ── 元素等待（超时时抛出 TimeoutException）────────────────────────────────

    def wait_visible(self, locator: Locator, timeout: int | None = None):
        self.logger.info("Wait visible: %s", locator.description)
        return self.waits.visible(locator, timeout=timeout)

    def wait_clickable(self, locator: Locator, timeout: int | None = None):
        self.logger.info("Wait clickable: %s", locator.description)
        return self.waits.clickable(locator, timeout=timeout)

    def wait_present(self, locator: Locator, timeout: int | None = None):
        self.logger.info("Wait present: %s", locator.description)
        return self.waits.present(locator, timeout=timeout)

    def wait_gone(self, locator: Locator, timeout: int | None = None) -> bool:
        self.logger.info("Wait gone: %s", locator.description)
        return self.waits.gone(locator, timeout=timeout)

    # ── 元素点击与文本输入 ─────────────────────────────────────────────────────

    def tap(self, locator: Locator, timeout: int | None = None) -> None:
        self.logger.info("Tap: %s", locator.description)
        self.wait_clickable(locator, timeout=timeout).click()

    def enter_text(
        self,
        locator: Locator,
        text: str,
        timeout: int | None = None,
        clear: bool = True,
    ) -> None:
        element = self.wait_visible(locator, timeout=timeout)
        self.logger.info("Input '%s' into %s", text, locator.description)
        element.click()
        if clear:
            element.clear()
        element.send_keys(text)

    # ── 元素状态查询（返回 bool，不抛异常，适合条件判断）────────────────────

    def is_visible(self, locator: Locator, timeout: int | None = 3) -> bool:
        try:
            self.wait_visible(locator, timeout=timeout)
            return True
        except TimeoutException:
            return False

    def is_present(self, locator: Locator, timeout: int | None = 3) -> bool:
        try:
            self.wait_present(locator, timeout=timeout)
            return True
        except TimeoutException:
            return False

    def is_enabled(self, locator: Locator, timeout: int | None = 3) -> bool:
        try:
            return bool(self.wait_present(locator, timeout=timeout).is_enabled())
        except TimeoutException:
            return False

    # ── 文本读取（依次尝试 text / label / value / name 属性）─────────────────

    def get_text(self, locator: Locator, timeout: int | None = None) -> str:
        element = self.wait_present(locator, timeout=timeout)
        return (
            element.text
            or element.get_attribute("label")
            or element.get_attribute("value")
            or element.get_attribute("name")
            or ""
        ).strip()

    def find_elements(self, locator: Locator):
        return self.driver.find_elements(locator.by, locator.value)

    def click_if_visible(self, locator: Locator, timeout: int | None = 3) -> bool:
        # 可见时点击并返回 True；不可见时返回 False，不抛异常（用于可选弹窗处理）
        if not self.is_visible(locator, timeout=timeout):
            return False
        self.tap(locator, timeout=timeout)
        return True

    # ── 键盘与 App 生命周期 ────────────────────────────────────────────────────

    def hide_keyboard(self) -> None:
        try:
            self.driver.hide_keyboard()
        except Exception:
            self.logger.info("Keyboard not shown, skip hide_keyboard")

    def background_app(self, seconds: int = 2) -> None:
        self.driver.background_app(seconds)

    def go_back(self) -> None:
        self.driver.back()

    def terminate_app(self, bundle_id: str = IOS_BUNDLE_ID) -> None:
        self.driver.terminate_app(bundle_id)

    def activate_app(self, bundle_id: str = IOS_BUNDLE_ID) -> None:
        self.driver.activate_app(bundle_id)

    # ── 手势操作 ──────────────────────────────────────────────────────────────

    def swipe(self, direction: str) -> None:
        self.logger.info("Swipe: %s", direction)
        self.driver.execute_script("mobile: swipe", {"direction": direction})

    def tap_screen_percent(self, x_ratio: float, y_ratio: float) -> None:
        # 按屏幕宽高比例点击，用于无精确定位器的元素（如相册权限弹窗兜底）
        size = self.driver.get_window_size()
        x = int(size["width"] * x_ratio)
        y = int(size["height"] * y_ratio)
        self.logger.info("Tap screen at percent: %.2f, %.2f -> (%s, %s)", x_ratio, y_ratio, x, y)
        self.driver.execute_script("mobile: tap", {"x": x, "y": y})

    def draw_paint_stroke_percent(
        self,
        x1_ratio: float,
        y1_ratio: float,
        x2_ratio: float,
        y2_ratio: float,
    ) -> None:
        # 在绘画 canvas 上执行触摸拖动笔画，用于需要涂抹才能激活按钮的步骤
        # 使用 W3C Pointer Action（press→move→release），比 mobile:tap 更能被绘画控件识别
        from selenium.webdriver.common.action_chains import ActionChains
        from selenium.webdriver.common.actions.action_builder import ActionBuilder
        from selenium.webdriver.common.actions.pointer_input import PointerInput
        from selenium.webdriver.common.actions import interaction

        size = self.driver.get_window_size()
        w, h = size["width"], size["height"]
        x1, y1 = int(w * x1_ratio), int(h * y1_ratio)
        x2, y2 = int(w * x2_ratio), int(h * y2_ratio)
        self.logger.info("Draw paint stroke: (%d,%d) → (%d,%d)", x1, y1, x2, y2)

        actions = ActionChains(self.driver)
        actions.w3c_actions = ActionBuilder(
            self.driver,
            mouse=PointerInput(interaction.POINTER_TOUCH, "touch"),
        )
        (
            actions.w3c_actions.pointer_action
            .move_to_location(x1, y1)
            .pointer_down()
            .pause(0.05)
            .move_to_location(x2, y2)
            .pause(0.05)
            .pointer_up()
        )
        actions.perform()

    def tap_element(self, locator: Locator, x_ratio: float = 0.5, y_ratio: float = 0.5, timeout: int | None = None) -> None:
        # 按元素矩形区域内的相对比例坐标点击，比 .click() 更接近真实用户行为
        element = self.wait_visible(locator, timeout=timeout)
        rect = element.rect
        x = int(rect["x"] + rect["width"] * x_ratio)
        y = int(rect["y"] + rect["height"] * y_ratio)
        self.logger.info(
            "Tap element by rect: %s at %.2f, %.2f -> (%s, %s)",
            locator.description,
            x_ratio,
            y_ratio,
            x,
            y,
        )
        self.driver.execute_script("mobile: tap", {"x": x, "y": y})
