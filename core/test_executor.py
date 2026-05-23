from __future__ import annotations

# 测试执行器：将 YAML 用例的 automation_key 映射到具体的业务操作序列
# run() 通过 getattr 动态查找同名方法，新增用例只需在此类中添加对应方法
# 每条用例对应 TestExecutor 里的一个函数，所有用例的执行逻辑都在同一个文件 core/test_executor.py 里。

from core.case_loader import SmokeCase
from core.locator import L
from core.logger import get_logger
from pages.components.agreement_dialog import AgreementDialog
from pages.components.ios_photo_picker_page import IOSPhotoPickerPage
from pages.components.startup_overlay_page import StartupOverlayPage
from pages.components.upload_action_sheet import UploadActionSheet
from pages.home_page import HomePage
from pages.inspiration_page import InspirationPage
from pages.inspiration_template_page import InspirationTemplatePage
from pages.interior_design_page import InteriorDesignPage
from pages.furniture_replace_page import FurnitureReplacePage
from pages.item_clear_page import ItemClearPage
from pages.main_tab_page import MainTabPage
from pages.onboarding_page import OnboardingPage
from pages.style_transform_page import StyleTransformPage
from pages.subscription_page import SubscriptionPage


class TestExecutor:
    def __init__(self, driver, config):
        self.driver = driver
        self.config = config
        self.logger = get_logger("TestExecutor", config.log_dir / "test_executor.log")

        # ── 页面对象初始化（所有用例共享同一批实例）──────────────────────────────
        self.agreement_dialog = AgreementDialog(driver, config)
        self.ios_photo_picker_page = IOSPhotoPickerPage(driver, config)
        self.startup_overlay_page = StartupOverlayPage(driver, config)
        self.upload_action_sheet = UploadActionSheet(driver, config)
        self.onboarding_page = OnboardingPage(driver, config)
        self.main_tab_page = MainTabPage(driver, config)
        self.home_page = HomePage(driver, config)
        self.interior_design_page = InteriorDesignPage(driver, config)
        self.style_transform_page = StyleTransformPage(driver, config)
        self.furniture_replace_page = FurnitureReplacePage(driver, config)
        self.item_clear_page = ItemClearPage(driver, config)
        self.inspiration_page = InspirationPage(driver, config)
        self.inspiration_template_page = InspirationTemplatePage(driver, config)
        self.subscription_page = SubscriptionPage(driver, config)

    # ── 用例调度入口 ────────────────────────────────────────────────────────────

    def run(self, case: SmokeCase) -> None:
        self.logger.info("Run test case %s | %s", case.case_id, case.title)
        # 通过 automation_key 动态查找方法，找不到时直接报错提示添加对应实现
        handler = getattr(self, case.automation_key, None)
        if handler is None:
            raise AssertionError(f"Unsupported automation key: {case.automation_key}")
        handler()

    # ── 通用前置辅助方法 ────────────────────────────────────────────────────────

    def ensure_home_shell(self) -> None:
        # 确保 App 处于首页状态：依次处理协议弹窗、引导页、订阅弹窗、新人好礼等启动遮罩
        self.agreement_dialog.agree_if_present()
        for _ in range(6):
            if self.main_tab_page.is_visible(self.main_tab_page.HOME_TAB, timeout=2) or self.main_tab_page.is_visible(
                self.main_tab_page.HOME_TAB_TEXT,
                timeout=2,
            ):
                break
            if self.onboarding_page.skip_if_present():
                continue
            if self.startup_overlay_page.dismiss_onboarding_subscription_if_present():
                continue
            if self.startup_overlay_page.dismiss_new_user_bonus_if_present():
                continue
            if self.startup_overlay_page.dismiss_first_week_discount_if_present():
                continue
            self.agreement_dialog.agree_if_present()
            break
        # 引导页跳过后 tab bar 可能短暂消失再出现，给足 30s 等待稳定后再执行 go_home
        self.main_tab_page.is_visible(self.main_tab_page.HOME_TAB, timeout=30)
        self.main_tab_page.go_home()
        if self.startup_overlay_page.dismiss_new_user_bonus_if_present():
            self.main_tab_page.assert_loaded()
        if self.startup_overlay_page.dismiss_first_week_discount_if_present():
            self.main_tab_page.assert_loaded()
        if self.subscription_page.dismiss_if_present():
            self.main_tab_page.assert_loaded()
            self.main_tab_page.go_home()
        # 引导页跳过后首页内容初始化较慢（冷启动可能需要30s以上），提前轮询以免 assert_loaded 超时
        self.home_page.is_visible(self.home_page.MENU_BUTTON, timeout=30)
        self.home_page.assert_loaded()

    def ensure_photo_permission(self) -> None:
        # 通过 Appium mobile: setPermission 预授权相册权限，避免测试中途出现权限弹窗
        bundle_id = getattr(self.config, "bundle_id", "")
        if not bundle_id:
            return
        try:
            self.driver.execute_script(
                "mobile: setPermission",
                {
                    "bundleId": bundle_id,
                    "access": {"photos": "yes"},
                },
            )
        except Exception as error:
            message = getattr(error, "msg", str(error)).splitlines()[0]
            self.logger.info("Skip pre-grant photos permission: %s", message)

    def _navigate_back_to_home(self, max_backs: int = 10) -> None:
        # 循环点击返回按钮直到首页可见。策略按优先级依次尝试：
        #   1. 应用自定义 _back_button（predicate，timeout=4s）
        #   2. 导航栏首个按钮（class chain，timeout=2s）
        #   3. 坐标兜底：点击屏幕左上角返回区域（iOS 返回按钮固定在此）
        _back_locators = [
            (L.ios_predicate('name CONTAINS "back_button"', "自定义返回按钮"), 4),
            (L.ios_class_chain(
                "**/XCUIElementTypeNavigationBar/XCUIElementTypeButton[1]",
                "导航栏返回按钮",
            ), 2),
        ]
        for _ in range(max_backs):
            if self.home_page.is_visible(self.home_page.MENU_BUTTON, timeout=2):
                break
            if self.main_tab_page.is_visible(self.main_tab_page.HOME_TAB, timeout=2):
                self.main_tab_page.go_home()
                break
            tapped = False
            for loc, timeout in _back_locators:
                try:
                    self.home_page.tap_element(loc, timeout=timeout)
                    tapped = True
                    break
                except Exception:
                    continue
            if not tapped:
                # 兜底：坐标点击左上角返回按钮区域（iOS 导航栏返回按钮固定位置）
                self.home_page.tap_screen_percent(0.06, 0.09)
        self.home_page.assert_loaded()

    def _tap_template_and_start_creation(self) -> None:
        # 点击第一个模板后尝试进入模板详情并点击「使用模板」
        # 若 App 直接跳过详情（如直接弹出上传或订阅），则跳过详情页操作
        self.inspiration_page.tap_first_template()
        if self.inspiration_template_page.is_on_detail_page(timeout=5):
            self.inspiration_template_page.tap_use_template()

    # ── 业务用例方法（每个方法对应 YAML 中的一个 automation_key）──────────────

    def banner_open_interior_design(self) -> None:
        self.ensure_home_shell()
        self.home_page.open_first_banner()
        self.interior_design_page.assert_loaded()

    def onboarding_continue_to_home(self) -> None:
        # 用例：逐步点击引导页「继续」直到完成引导，进入首页
        self.agreement_dialog.agree_if_present()
        if self.onboarding_page.is_visible(self.onboarding_page.TITLE, timeout=5):
            for _ in range(5):
                if not self.onboarding_page.tap_continue_if_present():
                    break
        self.startup_overlay_page.dismiss_onboarding_subscription_if_present()
        self.ensure_home_shell()

    def onboarding_skip_to_home(self) -> None:
        # 用例：点击「跳过」按钮直接跳过引导页，进入首页
        self.agreement_dialog.agree_if_present()
        self.onboarding_page.skip_if_present()
        self.startup_overlay_page.dismiss_onboarding_subscription_if_present()
        self.ensure_home_shell()

    def interior_design_room_photo_from_gallery(self) -> None:
        # 用例：从相册选择房间照片，完成室内设计创作流程，验证进入订阅页
        self.ensure_photo_permission()
        self.banner_open_interior_design()
        self.interior_design_page.choose_room_photo_from_gallery(
            self.upload_action_sheet,
            self.ios_photo_picker_page,
        )
        self.interior_design_page.complete_creation_submission_flow()
        self.subscription_page.assert_loaded()

    def style_transform_room_photo_from_gallery(self) -> None:
        # 用例：步骤1上传参考图→继续→步骤2上传房间图→继续，验证进入订阅页
        self.ensure_photo_permission()
        self.ensure_home_shell()
        self.home_page.open_style_transform()
        self.style_transform_page.assert_loaded()
        self.style_transform_page.choose_reference_photo_from_gallery(
            self.upload_action_sheet,
            self.ios_photo_picker_page,
        )
        self.style_transform_page.tap_continue()  # 步骤 1 → 步骤 2
        self.style_transform_page.choose_room_photo_from_gallery(
            self.upload_action_sheet,
            self.ios_photo_picker_page,
        )
        self.style_transform_page.wait_ready_to_continue()
        self.style_transform_page.tap_continue()  # 步骤 2 提交
        self.subscription_page.assert_loaded()

    def furniture_replace_room_photo_from_gallery(self) -> None:
        # 用例：步骤1上传房间图→继续→步骤2涂抹区域→继续，验证进入订阅页
        self.ensure_photo_permission()
        self.ensure_home_shell()
        self.home_page.open_furniture_replace()
        self.furniture_replace_page.assert_loaded()
        self.furniture_replace_page.choose_room_photo_from_gallery(
            self.upload_action_sheet,
            self.ios_photo_picker_page,
        )
        self.furniture_replace_page.tap_continue()  # 步骤 1 → 步骤 2（涂抹区域）
        self.furniture_replace_page.tap_paint_area()  # 涂抹一处激活继续按钮
        self.furniture_replace_page.tap_continue()  # 步骤 2 → 步骤 3（描述+参考图）
        self.furniture_replace_page.type_furniture_description("把抹掉的区域替换为一个平板电脑")
        self.furniture_replace_page.tap_immediate_replace()  # 步骤 3 提交
        self.subscription_page.assert_loaded()

    def item_clear_room_photo_from_gallery(self) -> None:
        # 用例：步骤1上传图片→开始创作→步骤2一键清除，验证进入订阅页
        self.ensure_photo_permission()
        self.ensure_home_shell()
        self.home_page.open_item_clear()
        self.item_clear_page.assert_loaded()
        self.item_clear_page.choose_room_photo_from_gallery(
            self.upload_action_sheet,
            self.ios_photo_picker_page,
        )
        self.item_clear_page.tap_start_creation()  # 步骤 1 → 步骤 2（涂抹区域）
        self.item_clear_page.tap_one_click_clear()  # 步骤 2：一键清除提交
        self.subscription_page.assert_loaded()

    def inspiration_first_template_create(self) -> None:
        # 用例：灵感页点击模板→进入变换风格流程→上传房间图→继续，验证进入订阅页
        self.ensure_photo_permission()
        self.ensure_home_shell()
        self.main_tab_page.go_inspiration()
        self.inspiration_page.assert_loaded()
        self.inspiration_page.assert_has_content_or_empty_state()
        self._tap_template_and_start_creation()
        # 模板点击后进入变换风格步骤 1（参考图已预填），继续完成房间图上传
        self.style_transform_page.tap_continue()  # 步骤 1 → 步骤 2
        self.style_transform_page.choose_room_photo_from_gallery(
            self.upload_action_sheet,
            self.ios_photo_picker_page,
        )
        self.style_transform_page.wait_ready_to_continue()
        self.style_transform_page.tap_continue()  # 步骤 2 提交
        self.subscription_page.assert_loaded()

    def inspiration_kitchen_category_first_template_create(self) -> None:
        # 用例：灵感页切换厨房分类→点击模板→变换风格流程→上传房间图，验证进入订阅页
        self.ensure_photo_permission()
        self.ensure_home_shell()
        self.main_tab_page.go_inspiration()
        self.inspiration_page.assert_loaded()
        self.inspiration_page.tap_kitchen_category()
        self.inspiration_page.wait_templates_loaded(timeout=15)
        self._tap_template_and_start_creation()
        # 模板点击后进入变换风格步骤 1（参考图已预填），继续完成房间图上传
        self.style_transform_page.tap_continue()  # 步骤 1 → 步骤 2
        self.style_transform_page.choose_room_photo_from_gallery(
            self.upload_action_sheet,
            self.ios_photo_picker_page,
        )
        self.style_transform_page.wait_ready_to_continue()
        self.style_transform_page.tap_continue()  # 步骤 2 提交
        self.subscription_page.assert_loaded()

    # ── 返回导航用例（逐级点击返回按钮直至首页）──────────────────────────────────

    def interior_design_back_to_home_before_subscription(self) -> None:
        # 用例：室内设计流程走完风格+模式选择后，逐级点击返回直至首页
        self.ensure_photo_permission()
        self.banner_open_interior_design()
        self.interior_design_page.choose_room_photo_from_gallery(
            self.upload_action_sheet, self.ios_photo_picker_page
        )
        self.interior_design_page.continue_to_style_step()
        self.interior_design_page.select_modern_simple_style()
        self.interior_design_page.continue_to_mode_step()
        self.interior_design_page.select_preserve_structure_mode()
        self._navigate_back_to_home()

    def style_transform_back_to_home_before_subscription(self) -> None:
        # 用例：变换风格流程上传参考图+房间图后，逐级点击返回直至首页
        self.ensure_photo_permission()
        self.ensure_home_shell()
        self.home_page.open_style_transform()
        self.style_transform_page.assert_loaded()
        self.style_transform_page.choose_reference_photo_from_gallery(
            self.upload_action_sheet, self.ios_photo_picker_page
        )
        self.style_transform_page.tap_continue()  # 步骤 1 → 步骤 2
        self.style_transform_page.choose_room_photo_from_gallery(
            self.upload_action_sheet, self.ios_photo_picker_page
        )
        self.style_transform_page.wait_ready_to_continue()
        self._navigate_back_to_home()

    def furniture_replace_back_to_home_before_subscription(self) -> None:
        # 用例：更换软装流程完成涂抹+描述输入后，逐级点击返回直至首页
        self.ensure_photo_permission()
        self.ensure_home_shell()
        self.home_page.open_furniture_replace()
        self.furniture_replace_page.assert_loaded()
        self.furniture_replace_page.choose_room_photo_from_gallery(
            self.upload_action_sheet, self.ios_photo_picker_page
        )
        self.furniture_replace_page.tap_continue()  # 步骤 1 → 步骤 2
        self.furniture_replace_page.tap_paint_area()
        self.furniture_replace_page.tap_continue()  # 步骤 2 → 步骤 3
        self.furniture_replace_page.type_furniture_description("把抹掉的区域替换为一个平板电脑")
        self._navigate_back_to_home()

    def item_clear_back_to_home_before_subscription(self) -> None:
        # 用例：清除物品流程进入涂抹步骤并确认按钮可点击后，逐级点击返回直至首页
        self.ensure_photo_permission()
        self.ensure_home_shell()
        self.home_page.open_item_clear()
        self.item_clear_page.assert_loaded()
        self.item_clear_page.choose_room_photo_from_gallery(
            self.upload_action_sheet, self.ios_photo_picker_page
        )
        self.item_clear_page.tap_start_creation()  # 步骤 1 → 步骤 2（涂抹区域）
        self.item_clear_page.draw_paint_stroke_percent(0.2, 0.45, 0.8, 0.45)
        self.item_clear_page.wait_clickable(self.item_clear_page.ONE_CLICK_CLEAR_BUTTON, timeout=10)
        self._navigate_back_to_home()

    def inspiration_first_template_back_to_home_before_subscription(self) -> None:
        # 用例：灵感页点击模板进入变换风格+上传房间图后，逐级返回首页
        self.ensure_photo_permission()
        self.ensure_home_shell()
        self.main_tab_page.go_inspiration()
        self.inspiration_page.assert_loaded()
        self.inspiration_page.assert_has_content_or_empty_state()
        self._tap_template_and_start_creation()
        self.style_transform_page.tap_continue()  # 步骤 1 → 步骤 2
        self.style_transform_page.choose_room_photo_from_gallery(
            self.upload_action_sheet, self.ios_photo_picker_page
        )
        self.style_transform_page.wait_ready_to_continue()
        self._navigate_back_to_home()

    def inspiration_kitchen_template_back_to_home_before_subscription(self) -> None:
        # 用例：灵感页厨房分类点击模板进入变换风格+上传房间图后，逐级返回首页
        self.ensure_photo_permission()
        self.ensure_home_shell()
        self.main_tab_page.go_inspiration()
        self.inspiration_page.assert_loaded()
        self.inspiration_page.tap_kitchen_category()
        self.inspiration_page.wait_templates_loaded(timeout=15)
        self._tap_template_and_start_creation()
        self.style_transform_page.tap_continue()  # 步骤 1 → 步骤 2
        self.style_transform_page.choose_room_photo_from_gallery(
            self.upload_action_sheet, self.ios_photo_picker_page
        )
        self.style_transform_page.wait_ready_to_continue()
        self._navigate_back_to_home()

    # ── 退出按钮导航用例（上传图片后点右上角退出返回首页）──────────────────────

    def home_creation_entries_exit_to_home_after_upload(self) -> None:
        # 用例：四个首页创作入口各自上传图片后点退出，逐一验证能回到首页
        self.ensure_photo_permission()

        # ── 1. 室内设计：上传房间图后退出
        self.ensure_home_shell()
        self.banner_open_interior_design()
        self.interior_design_page.choose_room_photo_from_gallery(
            self.upload_action_sheet, self.ios_photo_picker_page
        )
        self.interior_design_page.tap_exit()
        self.home_page.assert_loaded()

        # ── 2. 变换风格：上传参考图后退出
        self.home_page.open_style_transform()
        self.style_transform_page.assert_loaded()
        self.style_transform_page.choose_reference_photo_from_gallery(
            self.upload_action_sheet, self.ios_photo_picker_page
        )
        self.style_transform_page.tap_exit()
        self.home_page.assert_loaded()

        # ── 3. 更换软装：上传房间图后退出
        self.home_page.open_furniture_replace()
        self.furniture_replace_page.assert_loaded()
        self.furniture_replace_page.choose_room_photo_from_gallery(
            self.upload_action_sheet, self.ios_photo_picker_page
        )
        self.furniture_replace_page.tap_exit()
        self.home_page.assert_loaded()

        # ── 4. 清除物品：上传图片后退出
        self.home_page.open_item_clear()
        self.item_clear_page.assert_loaded()
        self.item_clear_page.choose_room_photo_from_gallery(
            self.upload_action_sheet, self.ios_photo_picker_page
        )
        self.item_clear_page.tap_exit()
        self.home_page.assert_loaded()
