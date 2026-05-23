from __future__ import annotations

# 冒烟测试套件：从 YAML 用例文件加载用例，通过 pytest 参数化逐条执行
# 每条用例通过 automation_key 映射到 TestExecutor 中的对应方法
# 用例元信息（模块、版本、前置条件、预期结果）通过 allure 动态写入报告

import allure
import pytest

from core.case_loader import load_smoke_cases
from core.test_executor import TestExecutor as CaseExecutor


# ── 用例数据加载（模块导入时执行一次）─────────────────────────────────────────
SMOKE_CASES = load_smoke_cases("cases/furnish_smoke_cases_v1.0.1-2.yml")


def _run_case(case, driver, runtime_config):
    # 将用例元信息写入 allure 报告，方便在报告中直接查看用例详情
    allure.dynamic.title(f"{case.case_id} {case.title}")
    allure.dynamic.description(
        "\n".join(
            [
                f"模块: {case.module}",
                f"版本: {case.version}",
                f"前置条件: {case.precondition}",
                f"预期结果: {case.expected}",
                f"自动化方法: {case.automation_key}",
            ]
        )
    )
    # 初始化执行器并运行当前用例
    executor = CaseExecutor(driver, runtime_config)
    executor.run(case)


# ── 测试函数（pytest 参数化展开为多个独立测试项）──────────────────────────────
if not SMOKE_CASES:

    @pytest.mark.smoke
    @pytest.mark.skip(reason="cases/furnish_smoke_cases_v1.0.1-2.yml 暂无用例，跳过该批次。")
    def test_smoke_case_empty_suite():
        pass

else:

    @pytest.mark.smoke
    @pytest.mark.parametrize(
        "case",
        [pytest.param(case, id=case.pytest_id) for case in SMOKE_CASES],
    )
    def test_smoke_case(case, driver, runtime_config):
        _run_case(case, driver, runtime_config)
