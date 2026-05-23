# scripts

这里放本地辅助脚本，不放 pytest 用例。

```text
doctor.sh                       make doctor
build_ios_simulator.sh           make build-sim
install_ios_simulator.sh         make install-sim
seed_ios_simulator_state.sh      make seed-sim
seed_ios_simulator_photos.sh     make seed-photos
run_smoke.sh                     make test
```

模拟器常见准备顺序：

```bash
make doctor
make build-sim
make install-sim
make seed-photos
appium
make test SUITE=v1.0.1-1
```

`seed-sim` 和 `seed-photos` 依赖 `xcrun simctl`，只适用于模拟器。真机要手动准备相册图片和前置状态。
