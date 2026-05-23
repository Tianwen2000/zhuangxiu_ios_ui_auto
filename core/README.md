# core

这里是框架底座，业务页面和具体用例不放这里。

常看的几个文件：

```text
driver_factory.py   创建 Appium Driver
config.py           读取 YAML 配置
locator.py          统一封装 accessibility_id、predicate、xpath 等定位方式
base_page.py        页面基类，封装点击、等待、输入、截图
case_loader.py      读取 cases/ 里的 YAML
test_executor.py    把 automation_key 分发到具体自动化动作
screenshot.py       截图和报告附件处理
```

新增业务流程时，优先改 `pages/` 和 `test_executor.py`。只有等待、定位、截图、配置这类通用能力真的不够用时，再动 `core/`。
