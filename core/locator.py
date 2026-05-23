from __future__ import annotations

# 元素定位器模块：Locator 是不可变数据结构，L 是定位器工厂类
# 所有 Page Object 中的元素常量都通过 L.xxx() 创建，统一定位策略

from dataclasses import dataclass

from appium.webdriver.common.appiumby import AppiumBy


# ── 定位器数据结构 ──────────────────────────────────────────────────────────────
# frozen=True 保证定位器不被意外修改；slots=True 减少内存占用
@dataclass(frozen=True, slots=True)
class Locator:
    by: str          # AppiumBy 策略类型
    value: str       # 定位表达式
    description: str = ""  # 可读描述，用于日志和报错信息


# ── 定位器工厂 ──────────────────────────────────────────────────────────────────
# 所有方法均为 staticmethod，直接通过 L.xxx() 调用，无需实例化
class L:
    # accessibility_id：对应 iOS accessibilityIdentifier，开发侧主动设置，优先使用
    @staticmethod
    def accessibility_id(value: str, description: str = "") -> Locator:
        return Locator(AppiumBy.ACCESSIBILITY_ID, value, description or value)

    # ios_predicate：NSPredicate 查询，支持属性组合条件
    @staticmethod
    def ios_predicate(value: str, description: str = "") -> Locator:
        return Locator(AppiumBy.IOS_PREDICATE, value, description or value)

    # ios_class_chain：XCUITest 专属链式查询，性能优于 xpath
    @staticmethod
    def ios_class_chain(value: str, description: str = "") -> Locator:
        return Locator(AppiumBy.IOS_CLASS_CHAIN, value, description or value)

    # xpath：通用但性能较差，优先用以上三种
    @staticmethod
    def xpath(value: str, description: str = "") -> Locator:
        return Locator(AppiumBy.XPATH, value, description or value)

    # ios_text：按精确文本匹配，同时检查 name / label / value 三个属性
    @staticmethod
    def ios_text(text: str, description: str = "") -> Locator:
        escaped = text.replace('"', '\\"')
        predicate = f'name == "{escaped}" OR label == "{escaped}" OR value == "{escaped}"'
        return Locator(AppiumBy.IOS_PREDICATE, predicate, description or text)

    # ios_text_contains：按文本包含匹配，适用于动态拼接文案
    @staticmethod
    def ios_text_contains(text: str, description: str = "") -> Locator:
        escaped = text.replace('"', '\\"')
        predicate = (
            f'name CONTAINS "{escaped}" OR label CONTAINS "{escaped}" OR value CONTAINS "{escaped}"'
        )
        return Locator(AppiumBy.IOS_PREDICATE, predicate, description or text)
