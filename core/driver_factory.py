from __future__ import annotations

# Appium driver 工厂模块：根据配置构建对应平台的 driver 实例
# 目前支持 iOS（XCUITest）和 Android（UiAutomator2），通过 platform_name 区分

from appium import webdriver
from appium.options.android import UiAutomator2Options
from appium.options.ios import XCUITestOptions

from core.config import RuntimeConfig


def create_driver(config: RuntimeConfig):
    # ── 选择平台对应的 Options 类 ───────────────────────────────────────────────
    platform = config.platform_name.lower()
    if platform == "ios":
        options = XCUITestOptions()
    elif platform == "android":
        options = UiAutomator2Options()
    else:
        raise ValueError(f"Unsupported platform_name: {config.platform_name}")

    # ── 组装 Appium capabilities ────────────────────────────────────────────────
    capabilities = {
        "platformName": config.platform_name,
        "automationName": config.automation_name,
        "deviceName": config.device_name,
        "newCommandTimeout": config.new_command_timeout,
        "noReset": config.no_reset,
        "fullReset": config.full_reset,
        "autoAcceptAlerts": config.auto_accept_alerts,
    }

    # 可选字段：为空时不传递，避免 Appium 报 capability 无效
    if config.platform_version:
        capabilities["platformVersion"] = config.platform_version
    if config.udid:
        capabilities["udid"] = config.udid
    if config.app_path:
        # app 有值时 Appium 会自动安装；为空则直接用 bundleId 启动已安装的 App
        capabilities["app"] = config.app_path
    if config.bundle_id:
        capabilities["bundleId"] = config.bundle_id

    # 合并 YAML 中未被显式解析的额外 capability（如 wdaLocalPort、xcodeOrgId 等）
    capabilities.update(config.extra_caps)
    options.load_capabilities(capabilities)

    # ── 连接 Appium Server 并禁用隐式等待（改用显式等待） ──────────────────────
    driver = webdriver.Remote(config.appium_server, options=options)
    driver.implicitly_wait(0)
    return driver
