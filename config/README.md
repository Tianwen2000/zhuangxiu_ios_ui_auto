# config

这里放运行配置，不放测试代码。

```text
ios_simulator.example.yml      模拟器配置模板
ios_real_device.example.yml    真机配置模板
ios_real_device.local.yml      你的本地真机配置，不提交 git
```

平时最常改的是 `device_name`、`platform_version`、`udid`、`bundle_id`、`xcodeOrgId`、`wdaLocalPort`。每个 YAML 里已经写了注释，直接打开看即可。

常用运行方式：

```bash
# 默认模拟器
make test SUITE=v1.0.1-1

# 真机
make test SUITE=v1.0.1-1 CONFIG=config/ios_real_device.local.yml
```

注意：真机的 `udid`、开发者 Team ID 这类信息只放在本地 `local.yml`，不要提交。
