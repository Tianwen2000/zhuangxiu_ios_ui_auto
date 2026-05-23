# zhuangxiu_ios_ui_auto

这是给 `furnish` App 用的 iOS UI 自动化项目。现在的主流程很简单：

```text
YAML 用例 -> pytest 参数化 -> TestExecutor -> Page Object -> Appium -> HTML 报告
```

## 目录

```text
cases/      YAML 用例
tests/      pytest 执行入口
core/       框架底座，比如 driver、配置、等待、截图、报告增强
pages/      页面对象，元素定位和页面动作都写这里
config/     模拟器/真机配置
scripts/    本地辅助脚本
reports/    每次运行生成的报告、日志、截图
docs/       项目说明、排坑笔记、面试梳理
```

## 常用命令

如果你还在上一级 `ui_auto/`，先进入项目目录：

```bash
cd zhuangxiu_ios_ui_auto
```

第一次运行先装依赖：

```bash
make install
```

检查本机环境：

```bash
make doctor
```

跑测试前先启动 Appium：

```bash
appium
```

模拟器需要先开机。如果用例要从相册选图，先种一张测试图片：

```bash
make seed-photos
```

运行第一批用例：

```bash
make test SUITE=v1.0.1-1
```

运行真机：

```bash
make test SUITE=v1.0.1-1 CONFIG=config/ios_real_device.local.yml
```

只收集用例，不真正跑 App：

```bash
make collect
```

清理报告：

```bash
make reports-clean
```

## 新增用例怎么走

新增自动化用例一般改这几个地方：

```text
cases/   写 YAML 用例
pages/   补元素定位和页面动作
core/test_executor.py   把 YAML 里的 automation_key 接到具体动作
tests/   确认对应批次的 pytest 入口存在
```

当前用例批次用完整版本号区分，比如：

```text
v1.0.1-1 -> cases/furnish_smoke_cases_v1.0.1-1.yml -> tests/test_smoke_v1_0_1_1.py
v1.0.1-2 -> cases/furnish_smoke_cases_v1.0.1-2.yml -> tests/test_smoke_v1_0_1_2.py
```

Python 文件名不能带 `.` 和 `-`，所以 `SUITE=v1.0.1-1` 会映射成 `test_smoke_v1_0_1_1.py`。

## 测试报告

每次 `make test` 都会生成一个独立运行批次目录：

```text
reports/smoke_v1.0.1-1_YYYYMMDD_HHMMSS/
```

里面通常有：

```text
pytest-smoke-v1.0.1-1.html
logs/
screenshots/
allure-results/
```

`reports/` 是运行产物目录，历史报告可以清理。想保留某次报告，就不要删对应的 `reports/smoke_xxx/` 目录。

## 文档入口

日常优先看：

- [文档索引](docs/文档索引.md)
- [项目运行调试命令汇总](docs/项目运行调试命令汇总.md)
- [新增自动化测试用例举例](docs/用例相关/新增自动化测试用例举例.md)
- [用例版本号规则说明](docs/用例相关/用例版本号规则说明.md)
- [appium inspector使用教程](docs/环境和技术栈/appium%20inspector使用教程.md)
