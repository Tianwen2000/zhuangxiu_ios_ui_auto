# 清除物品页面对象：允许用户上传房间图片后 AI 智能清除指定物品

from core.base_page import BasePage
from core.locator import L


class ItemClearPage(BasePage):
    # ── 元素定位器 ─────────────────────────────────────────────────────────────
    TITLE = L.accessibility_id("item_clear_page_title", "清除物品页标题")
    BACK_BUTTON = L.accessibility_id("item_clear_back_button", "清除物品页返回按钮")
    EXIT_BUTTON = L.ios_text("退出", "清除物品页退出按钮")
    CTA_BUTTON = L.accessibility_id("item_clear_primary_button", "清除物品页主按钮")
    UPLOAD_BUTTON = L.ios_text("上传图片", "清除物品页上传图片按钮")
    ONE_CLICK_CLEAR_BUTTON = L.ios_text("一键清除", "清除物品步骤2一键清除按钮")

    # ── 页面断言 ───────────────────────────────────────────────────────────────
    def assert_loaded(self) -> None:
        self.assertions.assert_visible(self.TITLE, timeout=10)

    def assert_primary_action_visible(self) -> None:
        # 图片选取后主 CTA 按钮出现；不可见时改为断言上传按钮（兜底）
        if self.is_visible(self.CTA_BUTTON, timeout=5):
            return
        self.assertions.assert_visible(self.UPLOAD_BUTTON, timeout=10)

    # ── 页面操作 ───────────────────────────────────────────────────────────────
    def choose_room_photo_from_gallery(self, upload_action_sheet, photo_picker_page) -> None:
        # 点击上传按钮 → 弹出 ActionSheet → 选相册 → 在相册中选第一张 → 断言主按钮出现
        self.tap(self.UPLOAD_BUTTON, timeout=10)
        upload_action_sheet.choose_gallery()
        photo_picker_page.choose_first_photo()
        self.assertions.assert_visible(self.CTA_BUTTON, timeout=20)

    def go_back_to_previous_page(self) -> None:
        self.tap(self.BACK_BUTTON)

    def tap_exit(self) -> None:
        self.tap(self.EXIT_BUTTON)

    def tap_start_creation(self) -> None:
        # 步骤 1 主按钮：点击后进入步骤 2 涂抹区域
        self.tap(self.CTA_BUTTON, timeout=30)

    def tap_one_click_clear(self) -> None:
        # 步骤 2：先画一笔确保 canvas 就绪，再点「一键清除」提交；非会员跳转订阅页
        self.draw_paint_stroke_percent(0.2, 0.45, 0.8, 0.45)
        self.tap(self.ONE_CLICK_CLEAR_BUTTON, timeout=10)
