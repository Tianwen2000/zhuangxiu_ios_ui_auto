# UI自动化项目吃透指南

这个项目可以简单理解成一条链路：`make test SUITE=v1.0.1-1` 启动 pytest，pytest 从 `cases/*.yml` 读取用例，再通过 `automation_key` 找到 `core/test_executor.py` 里的方法，方法里调用 `pages/` 里的页面对象，最后由 Appium 去操作 iOS App，并把日志、截图、HTML 报告放到 `reports/`。

你面试时可以这么讲：这个项目不是录制脚本，而是“YAML 用例 + 执行器 + Page Object + Appium + 测试报告”的结构。YAML 负责描述业务用例，执行器负责把用例分发到具体自动化流程，Page Object 负责封装页面定位和点击输入，conftest 负责 driver、截图、日志和报告。

有开发源码时，最稳的做法是让开发给关键按钮、输入框、Tab、弹窗加稳定测试标识，比如 Flutter 里的 TestId。这样页面文案改了，自动化不容易挂。你这边写 Python 时优先用这些稳定标识定位元素。

没有开发源码时也能做，只是稳定性差一点。做法是用 Appium Inspector 连接真机或模拟器，打开元素树，优先找 `accessibility id`、`name`、`label` 这种比较稳定的属性；找不到再考虑 XPath。XPath 能用，但页面层级一变就容易坏，所以只能当兜底。

你要真正吃透这个项目，按这几个文件看就够了：

```text
cases/furnish_smoke_cases_v1.0.1-1.yml      # 用例写在哪里
tests/test_smoke_v1_0_1_1.py                # pytest 怎么把 YAML 变成测试项
core/case_loader.py                         # YAML 怎么被读成对象
core/test_executor.py                       # automation_key 怎么分发
pages/*.py                                  # 页面怎么定位和操作
conftest.py                                 # driver、截图、报告怎么接起来
Makefile                                    # 命令怎么跑起来
```

平时新增 case 的顺序也很固定：先写 YAML，再看 `automation_key` 有没有实现；没有就补 `TestExecutor` 方法；涉及新页面就补 `pages/`；最后跑 `make collect` 和 `make test SUITE=v1.0.1-1`。

常见面试问法可以这样答：

“你们怎么维护用例？”  
答：用例数据放 YAML，自动化实现放 Python。业务描述和代码分开，后面加 case 不用复制一堆脚本。

“元素定位怎么做？”  
答：有源码时优先让开发加稳定测试标识；无源码时用 Appium Inspector 看元素树，按 accessibility id、name、label、XPath 的优先级处理。

“报告怎么做？”  
答：pytest-html 生成 HTML 报告，Allure 附加日志和截图，失败时自动截图，跑完会按批次归档到 reports。

“为什么每条用例重启 App？”  
答：UI 自动化最怕前一条用例污染后一条状态。重启 App 慢一点，但更稳定，问题也更好定位。

“真机和模拟器有什么区别？”  
答：代码主体一样，差别主要在配置。模拟器不需要开发者账号；真机需要 udid、签名、WebDriverAgent 和设备信任。业务账号、沙盒账号、筑点数据这些是 App 后端或 Apple 账号层面的事情，不是 Python 自动化本身能凭空解决的。
