# pages

这里放 Page Object。简单理解就是：一个页面一个类，元素定位和页面动作都写在对应页面里。

常见写法：

```python
class HomePage(BasePage):
    STYLE_TRANSFORM_CARD = L.accessibility_id("home_feature_style_transform", "首页-变换风格")

    def open_style_transform(self) -> None:
        self.tap(self.STYLE_TRANSFORM_CARD)
```

用例不要直接写一堆定位点击，应该调用页面动作。比如 YAML 里写了某个 `automation_key`，`core/test_executor.py` 里分发到 `HomePage.open_style_transform()` 这类方法。

定位优先级一般是：

```text
accessibility_id > iOS predicate > 稳定文本 > xpath > 坐标兜底
```

公共弹窗、底部弹窗这类多个页面都会用的组件，放到 `pages/components/`。
