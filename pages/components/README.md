# pages/components

这里放可被多个页面复用的组件对象。

## 与 pages/ 的区别

| 放 `pages/` | 放 `pages/components/` |
|---|---|
| 完整独立页面（有自己的路由栈帧） | 弹窗、底部 sheet、浮层、系统 UI |
| 只被一个入口调用 | 会被多个页面调用 |
| 如 `InteriorDesignPage` | 如 `AgreementDialog`（首页/引导页都会弹出） |

## 当前组件

| 文件 | 说明 |
|------|------|
| `agreement_dialog.py` | 首次启动的用户协议弹窗 |
| `upload_action_sheet.py` | 点击"上传图片"后弹出的底部 sheet |
| `ios_photo_picker_page.py` | 系统相册选图页（iOS 原生 UI） |
| `startup_overlay_page.py` | 启动时可能出现的引导订阅/新用户福利浮层 |

## 实际示例（agreement_dialog.py）

协议弹窗在引导页和任意冷启动时都可能出现，因此抽为组件：

```python
from core.base_page import BasePage
from core.locator import L


class AgreementDialog(BasePage):
    AGREE_BUTTON = L.accessibility_id("agreement_accept_button", "协议同意按钮")
    DECLINE_BUTTON = L.accessibility_id("agreement_decline_button", "协议拒绝按钮")

    def agree_if_present(self) -> bool:
        # 存在则点击同意，不存在直接返回 False，不抛异常
        return self.click_if_visible(self.AGREE_BUTTON, timeout=5)
```

在 `TestExecutor` 中被多处调用：

```python
# ensure_home_shell 里
self.agreement_dialog.agree_if_present()

# onboarding_continue_to_home 里
self.agreement_dialog.agree_if_present()
```

## 实际示例（upload_action_sheet.py）

上传底部 sheet 会在室内设计、风格变换、更换软装等多个功能页弹出：

```python
class UploadActionSheet(BasePage):
    GALLERY_OPTION = L.accessibility_id("upload_sheet_gallery", "上传-从相册选择")
    CAMERA_OPTION = L.accessibility_id("upload_sheet_camera", "上传-拍照")

    def choose_from_gallery(self) -> None:
        self.tap(self.GALLERY_OPTION)
```

## 编写原则

- 组件方法应只做"这个组件内部的操作"，不感知外部页面状态
- `_if_present` 命名表示"存在则操作，不存在不报错"，返回 `bool`
- `assert_loaded` 在组件层面是可选的，弹窗类通常只需要 `agree_if_present` 这类柔性方法
