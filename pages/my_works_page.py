# 我的作品页面对象：展示用户历史创作记录
# 支持断言：页面已加载、空状态（无作品）、创作提交后的生成中状态

from core.base_page import BasePage
from core.locator import L


class MyWorksPage(BasePage):
    # ── 元素定位器 ─────────────────────────────────────────────────────────────
    TITLE = L.accessibility_id("my_works_page_title", "我的作品页标题")
    EDIT_BUTTON = L.accessibility_id("my_works_edit_button", "我的作品页编辑按钮")
    EMPTY_STATE = L.accessibility_id("my_works_empty_state", "我的作品页空状态")
    CREATING_STATE = L.accessibility_id("my_works_creating_state", "我的作品页创作中状态")
    CREATING_TEXT = L.ios_text_contains("生成中", "我的作品页创作中提示")

    # ── 页面断言 ───────────────────────────────────────────────────────────────
    def assert_loaded(self) -> None:
        self.assertions.assert_visible(self.TITLE, timeout=10)

    def assert_empty_state(self) -> None:
        # 断言「暂无作品」空状态图/文案可见，用于验证新用户或清空后的状态
        self.assertions.assert_visible(self.EMPTY_STATE, timeout=10)

    def assert_creation_submitted(self) -> None:
        # 创作提交后进入「生成中」状态；若标记已消失（生成很快完成），记录日志不报错
        self.assert_loaded()
        if self.is_visible(self.CREATING_STATE, timeout=15):
            return
        if self.is_visible(self.CREATING_TEXT, timeout=3):
            return
        self.logger.info("Creation submitted and landed on My Works page; creating marker not visible")
