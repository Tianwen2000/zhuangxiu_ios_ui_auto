# Appium Inspector 使用教程

这篇是从 0 到 1 看元素、写定位、落到自动化代码里的小笔记。它主要适合这种场景：没有 App 源码，或者虽然有源码，但你想确认手机上真实元素树里到底暴露了什么。

## 1. 先启动 Appium

先开一个终端启动 Appium Server：

```bash
appium --address 127.0.0.1 --port 4723
```

如果 4723 已经被自动化测试占了，也可以换 4722：

```bash
appium --address 127.0.0.1 --port 4722
```

注意：Inspector 里填哪个端口，终端里就要真的启动哪个端口。同一台真机同一时间最好只让一个 Appium session 连接，不然 WDA 容易互相抢。

## 2. 打开 Appium Inspector

Appium Inspector 里填：

```text
远程主机：127.0.0.1
远程端口：4723 或 4722
远程路径：/
```

真机示例 capabilities 可以参考：

```json
{
  "platformName": "iOS",
  "appium:automationName": "XCUITest",
  "appium:deviceName": "iPhone-D4FL79LDV4",
  "appium:platformVersion": "26.4.2",
  "appium:udid": "00008120-00027DA61E12601E",
  "appium:bundleId": "com.qb.zhuangxiu",
  "appium:noReset": true,
  "appium:fullReset": false,
  "appium:newCommandTimeout": 240,
  "appium:autoAcceptAlerts": false,
  "appium:forceAppLaunch": true,
  "appium:shouldTerminateApp": true,
  "appium:useNewWDA": false,
  "appium:xcodeOrgId": "FDYA8VRMV5",
  "appium:xcodeSigningId": "Apple Development",
  "appium:wdaLocalPort": 8110
}
```

如果报 `device was not, or could not be, unlocked`，就是手机锁屏了。手动解锁手机、保持亮屏，再点“启动会话”。建议测试时把手机自动锁定临时改成“永不”。

## 3. 怎么看元素

启动会话后，左边是手机画面，中间是“应用源”，右边是“选定的元素”。

正确操作是：直接在左边手机画面点某个按钮或卡片，Inspector 会在中间元素树里选中它，右边会显示可用定位方式和属性。没有就需要一直点那个三角形展开所有的元素树，直到看到有相关按钮的文案元素出现。

不要右键点“检查元素”。那个打开的是浏览器 DevTools，只能看到 Appium Inspector 这个客户端自己的 HTML，不是手机 App 的元素树。我们要看的是真正的 App 元素，比如：

```xml
<XCUIElementTypeButton name="interior_design_continue_button" label="继续">
```

常看的属性有：

```text
type
name
label
value
visible
enabled
x / y / width / height
```

一般来说，像 `interior_design_continue_button`、`home_feature_style_transform` 这种英文下划线的 `name`，就是比较稳定的自动化 id；像“继续”“退出”“AI室内设计”这种中文 `label/value`，是页面文案，也能定位，但没有专门 id 稳。

## 4. 定位方式怎么选

无源码情况下，不是直接复制浏览器 DevTools 的 XPath。正确顺序大概是：

```text
1. accessibility_id
2. iOS Predicate
3. iOS Class Chain
4. 文本定位
5. XPath
6. 坐标点击
```

如果右侧看到：

```text
accessibility id: interior_design_continue_button
```

代码里优先写：

```python
CONTINUE_BUTTON = L.accessibility_id(
    "interior_design_continue_button",
    "室内设计页继续按钮",
)
```

如果没有稳定 id，只有中文：

```text
label: 继续
```

可以写：

```python
CONTINUE_BUTTON = L.ios_text("继续", "继续按钮")
```

如果想按属性条件筛：

```python
CONTINUE_BUTTON = L.ios_predicate(
    'name == "继续" OR label == "继续"',
    "继续按钮",
)
```

`ios_predicate` 不是“路径”，它更像是查询条件：在当前页面所有元素里找符合条件的那个元素。XPath 和 class chain 才更像按层级/路径找。

## 5. 一个完整例子：定位“继续”按钮

假设在 Appium Inspector 里点中“继续”按钮后看到：

```xml
<XCUIElementTypeButton name="interior_design_continue_button" label="继续">
```

那 Page Object 里可以这样写。比如放在 `pages/interior_design_page.py`：

```python
from core.base_page import BasePage
from core.locator import L


class InteriorDesignPage(BasePage):
    TITLE = L.accessibility_id("interior_design_page_title", "室内设计页标题")
    CONTINUE_BUTTON = L.accessibility_id(
        "interior_design_continue_button",
        "室内设计页继续按钮",
    )

    def assert_loaded(self) -> None:
        self.assertions.assert_visible(self.TITLE, timeout=10)

    def tap_continue(self) -> None:
        self.tap(self.CONTINUE_BUTTON, timeout=30)
```

Page 文件主要写两类东西：

```text
这个页面有哪些元素
这个页面可以做哪些动作
```

不要把整条用例全部塞到 Page 文件里。Page 只负责“这个页面能做什么”。

## 6. 再把它串成一条用例

完整业务流程放在 `core/test_executor.py`。比如 YAML 里有：

```yaml
- id: 3
  title: 室内设计上传图片后进入下一步
  module: 首页
  version: v1.0.1-1
  precondition: 首页可正常进入。
  steps:
    - 点击首页室内设计。
    - 点击继续。
  expected: 成功进入下一步。
  automation_key: interior_design_continue_example
  tags:
    - smoke
```

那 `core/test_executor.py` 里就要有同名方法：

```python
def interior_design_continue_example(self) -> None:
    self.ensure_home_shell()
    self.banner_open_interior_design()
    self.interior_design_page.assert_loaded()
    self.interior_design_page.tap_continue()
```

`automation_key` 的作用就是把 YAML 用例和真正的 Python 自动化方法绑定起来。

## 7. 三层分工记住就行

这个项目大概是这样分层的：

```text
cases/      写给人看的用例，顺便用 automation_key 绑定自动化方法
pages/      写页面元素定位和单页面动作
core/       写框架底座能力，比如 driver、等待、断言、定位封装、用例执行器
tests/      pytest 入口，把 YAML case 展开成一条条 pytest 用例
```

新增一条自动化用例时，通常不是只改一个地方，而是：

```text
1. 用 Appium Inspector 看元素树
2. 在 pages/ 里补元素定位和页面动作
3. 在 core/test_executor.py 里串完整业务流程
4. 在 cases/ 的 YAML 里加用例和 automation_key
5. 跑 pytest，看终端里的点点、F、E 和 HTML 报告
```

终端里 `.` 代表一条用例通过，`F` 代表断言失败，`E` 代表执行报错。顺序来自 YAML 里的 `cases:` 顺序，pytest 会通过 `pytest.mark.parametrize` 把它们展开成一条条测试。

