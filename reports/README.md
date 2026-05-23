# reports

这里放运行产物，不放源码。

每次 `make test` 会生成一个独立批次目录，比如：

```text
reports/smoke_v1.0.1-1_20260523_164237/
```

里面通常包含：

```text
pytest-smoke-v1.0.1-1.html   HTML 测试报告
logs/                        日志
screenshots/                 截图
allure-results/              Allure 原始数据
```

清理历史报告：

```bash
make reports-clean
```

`reports/` 下的运行批次都属于可再生成内容，只有你想人工保留某次报告时才需要特意留下。
