from __future__ import annotations

# iOS 系统相册选择器组件：封装从系统相册选取图片的完整交互流程
# 处理相册权限弹窗、最近项目相簿入口、选取第一张照片、确认选取按钮等步骤

from selenium.common.exceptions import TimeoutException, WebDriverException

from core.base_page import BasePage
from core.locator import L, Locator


class IOSPhotoPickerPage(BasePage):
    # ── 元素定位器 ─────────────────────────────────────────────────────────────

    # 系统权限弹窗（XCUIElementTypeAlert，用于快速判断弹窗是否存在）
    PHOTO_PERMISSION_ALERT = L.ios_class_chain(
        "**/XCUIElementTypeAlert[1]",
        "相册权限系统弹窗",
    )
    # 权限弹窗内的文案定位器（作为辅助判断）
    PHOTO_PERMISSION_PROMPTS = (
        L.ios_text_contains("想访问", "相册权限提示文案"),
        L.ios_text_contains("照片图库", "相册权限提示文案"),
        L.ios_text_contains("Photo Library", "Photo library permission prompt"),
        L.ios_text_contains("photo library", "Photo library permission prompt"),
    )
    # 权限弹窗中允许完全访问的按钮（中英文多种变体，按优先级排列）
    FULL_ACCESS_BUTTONS = (
        L.ios_text_contains("允许完全访问", "相册权限允许完全访问"),
        L.ios_text("允许完全访问", "相册权限允许完全访问"),
        L.ios_text_contains("允许访问所有照片", "相册权限允许访问所有照片"),
        L.ios_text("允许访问所有照片", "相册权限允许访问所有照片"),
        L.ios_text_contains("Allow Full Access", "Photo permission allow full access"),
        L.ios_text("Allow Full Access", "Photo permission allow full access"),
        L.ios_text_contains("Allow Access to All Photos", "Photo permission allow all photos"),
        L.ios_text("Allow Access to All Photos", "Photo permission allow all photos"),
        L.ios_text("OK", "系统确认按钮"),
        L.ios_text("好", "系统确认按钮"),
    )
    # 「最近项目」相簿入口（中英文）
    RECENTS_ALBUMS = (
        L.ios_text("最近项目", "最近项目相簿"),
        L.ios_text_contains("最近", "最近项目相簿"),
        L.ios_text_contains("所有照片", "所有照片相簿"),
        L.ios_text_contains("全部照片", "全部照片相簿"),
        L.ios_text("Recents", "Recents album"),
        L.ios_text_contains("Recents", "Recents album"),
        L.ios_text_contains("All Photos", "All Photos album"),
    )
    # 相簿中第一张可见且可选的图片（从严到宽依次尝试）
    FIRST_VISIBLE_CELL = L.ios_class_chain(
        "**/XCUIElementTypeCell[`visible == 1 AND enabled == 1`][1]",
        "系统相册第一个可选单元格",
    )
    FIRST_VISIBLE_IMAGE = L.ios_class_chain(
        "**/XCUIElementTypeImage[`visible == 1`][1]",
        "系统相册第一张可见图片",
    )
    ALL_VISIBLE_IMAGES = L.ios_class_chain(
        "**/XCUIElementTypeImage[`visible == 1`]",
        "系统相册所有可见图片",
    )
    # 真机上 enabled 属性可能不为 1，去掉 enabled 限制
    FIRST_CELL_NO_ENABLED = L.ios_class_chain(
        "**/XCUIElementTypeCell[`visible == 1`][1]",
        "系统相册第一个可见单元格（不限 enabled）",
    )
    # 最宽松兜底：不加任何条件，直接取第一个 Cell
    FIRST_ANY_CELL = L.ios_class_chain(
        "**/XCUIElementTypeCollectionView[1]/XCUIElementTypeCell[1]",
        "系统相册 CollectionView 第一个单元格",
    )
    # PHPickerViewController（iOS 14+）中照片网格项可能是 Button 类型
    FIRST_PHOTO_BUTTON = L.ios_class_chain(
        "**/XCUIElementTypeScrollView[1]/**/XCUIElementTypeButton[`visible == 1`][2]",
        "PHPicker 相册第一张图片按钮（跳过第1个导航按钮）",
    )
    FIRST_ANY_BUTTON_IN_SCROLL = L.ios_class_chain(
        "**/XCUIElementTypeScrollView[1]/XCUIElementTypeButton[1]",
        "PHPicker 滚动区域第一个按钮",
    )
    # iOS 26 真机上照片缩略图有时暴露为带“照片/Photo”文案的 Button/Cell
    FIRST_PHOTO_LIKE_BUTTON = L.ios_class_chain(
        '**/XCUIElementTypeButton[`visible == 1 AND (name CONTAINS "照片" OR label CONTAINS "照片" OR name CONTAINS "图片" OR label CONTAINS "图片" OR name CONTAINS "Photo" OR label CONTAINS "Photo")`][1]',
        "系统相册第一张照片按钮",
    )
    FIRST_PHOTO_LIKE_CELL = L.ios_class_chain(
        '**/XCUIElementTypeCell[`visible == 1 AND (name CONTAINS "照片" OR label CONTAINS "照片" OR name CONTAINS "图片" OR label CONTAINS "图片" OR name CONTAINS "Photo" OR label CONTAINS "Photo")`][1]',
        "系统相册第一张照片单元格",
    )
    # iOS 14+ 有限访问模式下，相册内部出现的"允许访问所有照片"提示（非系统 Alert）
    IN_PICKER_FULL_ACCESS_BUTTONS = (
        L.ios_text("Allow Full Access", "相册内允许完全访问按钮"),
        L.ios_text_contains("Allow Full Access", "相册内允许完全访问按钮"),
        L.ios_text("允许完全访问", "相册内允许完全访问按钮"),
        L.ios_text_contains("允许完全访问", "相册内允许完全访问按钮"),
        L.ios_text("Select More Photos", "相册内选择更多照片按钮"),
        L.ios_text_contains("Select More", "相册内选择更多照片按钮"),
        L.ios_text_contains("选择更多照片", "相册内选择更多照片按钮"),
    )
    # 选取完成确认按钮（不同 iOS 版本和选取模式文案不同）
    CONFIRM_BUTTONS = (
        L.ios_text_contains("完成", "相册完成按钮"),
        L.ios_text("完成", "相册完成按钮"),
        L.ios_text_contains("添加", "相册添加按钮"),
        L.ios_text("添加", "相册添加按钮"),
        L.ios_text_contains("选取", "相册选取按钮"),
        L.ios_text("选取", "相册选取按钮"),
        L.ios_text_contains("使用照片", "使用照片按钮"),
        L.ios_text("使用照片", "使用照片按钮"),
        L.ios_text_contains("Done", "Photo picker Done button"),
        L.ios_text("Done", "Photo picker Done button"),
        L.ios_text_contains("Add", "Photo picker Add button"),
        L.ios_text("Add", "Photo picker Add button"),
        L.ios_text_contains("Choose", "Photo picker Choose button"),
        L.ios_text("Choose", "Photo picker Choose button"),
        L.ios_text_contains("Use Photo", "Use Photo button"),
        L.ios_text("Use Photo", "Use Photo button"),
    )

    # ── 主流程 ─────────────────────────────────────────────────────────────────

    def choose_first_photo(self) -> None:
        # 完整选图流程：处理权限弹窗 → 进入最近项目 → 选第一张 → 确认
        self.allow_photo_access_if_present()
        self.open_recents_album_if_present()
        self.tap_first_visible_photo()
        self.confirm_selection_if_present()

    # ── 分步操作 ───────────────────────────────────────────────────────────────

    def allow_photo_access_if_present(self) -> None:
        # 先尝试通过 mobile: alert API 处理系统弹窗（最快路径）
        if self._accept_system_alert_if_present():
            self._wait_permission_alert_gone()
            return

        # 没有权限弹窗时直接跳过，避免无效等待
        if not self.is_visible(self.PHOTO_PERMISSION_ALERT, timeout=1):
            return

        for locator in self.FULL_ACCESS_BUTTONS:
            if self._tap_if_present(locator, timeout=1):
                self._wait_permission_alert_gone()
                return

        if self._permission_alert_visible():
            self.logger.info("Tap iOS photo permission full-access fallback")
            self.tap_screen_percent(0.5, 0.69)
            self._wait_permission_alert_gone()

    def open_recents_album_if_present(self) -> None:
        # 相册列表页存在「最近项目」入口时点击进入；不存在时跳过（已在相簿内）
        for locator in self.RECENTS_ALBUMS:
            if self._tap_if_present(locator, timeout=2):
                return

    def tap_first_visible_photo(self) -> None:
        # 诊断：先统计关键元素数量，帮助排查真机上的元素类型差异
        try:
            src = self.driver.page_source
            self.logger.info(
                "Photo picker element counts — Cell:%d Button:%d Image:%d",
                src.count("XCUIElementTypeCell"),
                src.count("XCUIElementTypeButton"),
                src.count("XCUIElementTypeImage"),
            )
        except Exception:
            pass

        if self._is_ios_26_or_newer():
            self._tap_first_visible_photo_ios26()
            return

        self._tap_first_visible_photo_legacy()

    def _tap_first_visible_photo_legacy(self) -> None:
        # iOS 17 模拟器原本稳定通过，继续优先使用 Cell 路径，避免坐标兜底误点。
        if self._tap_if_present(self.FIRST_VISIBLE_CELL, timeout=10):
            return
        if self._tap_if_present(self.FIRST_VISIBLE_IMAGE, timeout=3):
            return
        if self._tap_if_present(self.FIRST_CELL_NO_ENABLED, timeout=3):
            return
        if self._tap_if_present(self.FIRST_ANY_CELL, timeout=3):
            return
        if self._tap_if_present(self.FIRST_PHOTO_BUTTON, timeout=3):
            return
        if self._tap_if_present(self.FIRST_ANY_BUTTON_IN_SCROLL, timeout=3):
            return
        if self._tap_if_present(self.FIRST_PHOTO_LIKE_BUTTON, timeout=3):
            return
        if self._tap_if_present(self.FIRST_PHOTO_LIKE_CELL, timeout=3):
            return
        if self._tap_photo_grid_coordinate_fallback():
            return
        raise AssertionError("Expected at least one selectable photo in iOS photo picker")

    def _tap_first_visible_photo_ios26(self) -> None:
        # iOS 26 真机上宽泛 Cell/Button 可能点到顶部“照片”等非缩略图按钮。
        # 先从 Image 列表里找真正落在网格区域的缩略图。
        if self._tap_first_grid_image():
            return
        if self._tap_if_present(self.FIRST_VISIBLE_IMAGE, timeout=3):
            return
        if self._tap_photo_grid_coordinate_fallback():
            return

        # 旧版 picker / 元素树较稳定的设备兜底。
        if self._tap_if_present(self.FIRST_VISIBLE_CELL, timeout=5):
            return
        if self._tap_if_present(self.FIRST_CELL_NO_ENABLED, timeout=3):
            return
        if self._tap_if_present(self.FIRST_ANY_CELL, timeout=3):
            return
        # PHPickerViewController（iOS 14+）照片网格项为 Button 类型
        if self._tap_if_present(self.FIRST_PHOTO_BUTTON, timeout=3):
            return
        if self._tap_if_present(self.FIRST_ANY_BUTTON_IN_SCROLL, timeout=3):
            return
        raise AssertionError("Expected at least one selectable photo in iOS photo picker")

    def confirm_selection_if_present(self) -> None:
        # 单选模式下相册自动关闭无需确认；多选模式下需要点击「完成」等按钮
        for locator in self.CONFIRM_BUTTONS:
            if self._tap_if_present(locator, timeout=1):
                return

    # ── 内部辅助方法 ───────────────────────────────────────────────────────────

    def _tap_if_present(self, locator: Locator, timeout: int = 3) -> bool:
        try:
            self.tap_element(locator, timeout=timeout)
        except (TimeoutException, WebDriverException):
            return False
        return True

    def _is_ios_26_or_newer(self) -> bool:
        raw_version = str(
            getattr(self.config, "platform_version", "")
            or self.driver.capabilities.get("platformVersion", "")
            or ""
        )
        try:
            return int(raw_version.split(".", 1)[0]) >= 26
        except (TypeError, ValueError):
            return False

    def _tap_first_grid_image(self) -> bool:
        try:
            size = self.driver.get_window_size()
            images = self.find_elements(self.ALL_VISIBLE_IMAGES)
        except WebDriverException:
            return False

        min_y = size["height"] * 0.16
        min_side = min(size["width"], size["height"]) * 0.10
        for image in images:
            try:
                rect = image.rect
            except WebDriverException:
                continue
            width = rect.get("width", 0)
            height = rect.get("height", 0)
            if rect.get("y", 0) < min_y or width < min_side or height < min_side:
                continue
            x = int(rect["x"] + width / 2)
            y = int(rect["y"] + height / 2)
            self.logger.info("Tap first photo grid image by rect -> (%s, %s), rect=%s", x, y, rect)
            try:
                self.driver.execute_script("mobile: tap", {"x": x, "y": y})
            except WebDriverException:
                return False
            return True
        return False

    def _tap_photo_grid_coordinate_fallback(self) -> bool:
        # iOS 新版本真机系统相册可能不把缩略图稳定暴露给 XCUITest。
        # 只在所有元素定位失败后，才点击第一个缩略图常见位置作为兜底。
        try:
            self.logger.info("Tap iOS photo grid coordinate fallback")
            self.tap_screen_percent(0.20, 0.34)
        except WebDriverException:
            return False
        return True

    def _accept_system_alert_if_present(self) -> bool:
        # 通过 Appium mobile: alert API 直接操作系统弹窗，比 XPath/Predicate 更稳定
        try:
            buttons = self.driver.execute_script("mobile: alert", {"action": "getButtons"})
        except WebDriverException:
            return False

        labels = [str(button) for button in buttons or []]
        self.logger.info("iOS system alert buttons: %s", labels)
        preferred_labels = (
            "允许完全访问",
            "允许访问所有照片",
            "Allow Full Access",
            "Allow Access to All Photos",
            "OK",
            "好",
        )
        for preferred in preferred_labels:
            matched = next((label for label in labels if preferred in label), None)
            if matched:
                self.driver.execute_script(
                    "mobile: alert",
                    {"action": "accept", "buttonLabel": matched},
                )
                return True
        return False

    def _permission_alert_visible(self) -> bool:
        # 检查系统 Alert 或权限相关文案是否可见（用于兜底坐标点击前的判断）
        if self.is_visible(self.PHOTO_PERMISSION_ALERT, timeout=1):
            return True
        return any(self.is_visible(locator, timeout=1) for locator in self.PHOTO_PERMISSION_PROMPTS)

    def _wait_permission_alert_gone(self) -> None:
        try:
            self.wait_gone(self.PHOTO_PERMISSION_ALERT, timeout=5)
        except TimeoutException:
            self.logger.info("Photo permission alert still visible after allow attempt")
