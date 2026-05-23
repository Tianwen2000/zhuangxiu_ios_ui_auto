# cases

这里放 YAML 用例，不放 Python 测试代码，也不放上传图片、视频这类资源。

当前批次：

```text
furnish_smoke_cases_v1.0.1-1.yml  # 当前第一批用例
furnish_smoke_cases_v1.0.1-2.yml  # 第二批预留
```

用例版本号跟 App 版本和执行批次走：App 是 `v1.0.1`，第一批就是 `v1.0.1-1`，第二批就是 `v1.0.1-2`。以后 App 升到 `v1.0.2`，就按 `v1.0.2-1`、`v1.0.2-2` 继续排。

运行时直接指定批次：

```bash
make test SUITE=v1.0.1-1
```
