# tests

这里放 pytest 执行入口。真正的业务步骤主要来自 `cases/` 和 `core/test_executor.py`。

当前入口：

```text
test_smoke_v1_0_1_1.py   对应 SUITE=v1.0.1-1
test_smoke_v1_0_1_2.py   对应 SUITE=v1.0.1-2
```

注意：命令里的 `SUITE=v1.0.1-1` 可以带点和横线，但 Python 文件名不适合这么写，所以会映射成 `test_smoke_v1_0_1_1.py`。
