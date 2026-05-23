# =============================================================================
# conftest.py —— pytest 公共配置入口
#
# "conf" 取自 configuration（配置），"test" 取自 pytest 测试框架。
# pytest 在启动时会自动找到并加载这个文件，无需手动 import。
#
# 这个文件统一管理以下四类内容：
#
#   1. 自定义命令行参数（pytest_addoption）
#      向 pytest 注册项目专属的 --device-config、--qa-screenshot-policy 等选项，
#      运行时可通过命令行传入，在 fixture 和 hook 里通过 config.getoption() 读取。
#
#   2. Session 级公共 fixture（runtime_config / driver）
#      scope="session" 表示整个测试会话只初始化一次，所有用例共享同一个 driver 实例，
#      避免每条用例都重新建连接（Appium 建连耗时 10～30 秒）。
#      driver fixture 在 yield 之前启动 app，yield 之后负责关闭 app 并退出 driver。
#
#   3. autouse fixture（_reset_app_per_test）
#      autouse=True 表示对所有用例自动生效，无需在测试函数里声明。
#      每条用例开始前通过 terminate + activate 重启 app，保证用例之间状态隔离。
#      第一条用例跳过重启（session driver 初始化时已经启动了 app）。
#
#   4. 页面对象 fixture（home_page / driver_page 等）
#      把每个 Page Object 封装成 fixture，测试函数直接在参数列表里声明需要哪个页面，
#      pytest 自动注入，无需在测试里手动 new。
#
# 除此之外，这个文件还承担 pytest-html 报告的汉化和增强：
#
#   5. pytest-html hook（pytest_html_report_title 等）
#      把报告标题、表头、结果标签、日志分区标题全部替换为中文。
#      注意：只翻译页面展示层，不修改数据层的英文 result 值（Passed/Failed），
#      否则 pytest-html 内置的筛选器会因匹配不上而把所有行过滤掉。
#
#   6. pytest_runtest_makereport hook
#      hookwrapper=True 表示在原有 hook 执行前后各插入一段逻辑。
#      yield 之后拿到本条用例的执行报告，判断是否需要截图，
#      并把用例信息卡片和截图一起注入到 report.extras，
#      最终由 pytest-html 渲染到 HTML 报告的展开区域。
# =============================================================================

from __future__ import annotations

import html
import re
import warnings

import pytest

from core.config import load_config
from core.driver_factory import create_driver
from pages.components.agreement_dialog import AgreementDialog
from pages.components.ios_photo_picker_page import IOSPhotoPickerPage
from pages.components.upload_action_sheet import UploadActionSheet
from pages.home_page import HomePage
from pages.main_tab_page import MainTabPage
from pages.my_works_page import MyWorksPage
from pages.onboarding_page import OnboardingPage
from pages.feedback_page import FeedbackPage
from pages.home_drawer_page import HomeDrawerPage
from pages.inspiration_page import InspirationPage
from pages.interior_design_page import InteriorDesignPage
from pages.item_clear_page import ItemClearPage
from pages.furniture_replace_page import FurnitureReplacePage
from pages.legal_page import LegalPage
from pages.style_transform_page import StyleTransformPage
from core.path_helper import QA_ROOT, ensure_reports_base_dir
from core.screenshot import ScreenshotArtifact, capture_screenshot


# --qa-screenshot-policy 支持的合法值
SCREENSHOT_POLICIES = {"all", "failed", "none"}

# pytest_id → 中文标题映射，供 HTML 报告结果表用例列展示中文标题
try:
    from core.case_loader import load_smoke_cases as _load_smoke_cases
    _CASE_TITLE_BY_PYTEST_ID: dict[str, str] = {}
    for _case_file in sorted((QA_ROOT / "cases").glob("furnish_smoke_cases_*.yml")):
        _CASE_TITLE_BY_PYTEST_ID.update(
            {c.pytest_id: c.title for c in _load_smoke_cases(_case_file)}
        )
except Exception:
    _CASE_TITLE_BY_PYTEST_ID = {}

# 注入到 pytest-html 报告 <head> 的 JS 脚本，负责：
#   - 把报告页面的固定文字替换为中文
#   - 把结果列（col-result）的英文标签翻译为中文（只改 DOM 文字，不动数据层）
#   - 把所有用例行默认展开，直接显示截图和操作记录，无需手动点击
#   - 为截图缩略图添加点击放大功能
# pytest-html 渲染结果表是异步的，所以用多个 setTimeout 分批执行确保覆盖到。
PYTEST_HTML_LOCALIZATION_SCRIPT = """
<script>
// 先隐藏 pytest-html 自带的环境区块。pytest-html 4.x 会先写一个空表格，
// 后续再用内置 JS 填充内容；CSS 兜底可以避免表格被重新渲染后露出来。
const qaHideEnvironmentStyle = document.createElement("style");
qaHideEnvironmentStyle.textContent = "#environment-header, #environment { display: none !important; }";
document.head.appendChild(qaHideEnvironmentStyle);

document.addEventListener("DOMContentLoaded", function () {
  // pytest-html 4.x 由 Vue 异步渲染，DOMContentLoaded 时 Environment 区块尚未写入 DOM，
  // 所以不能在这里一次性删除，需要在 MutationObserver 和 polishQaDetails 里持续检测删除。
  function removeEnvironmentSection() {
    const header = document.getElementById("environment-header");
    const table = document.getElementById("environment");
    if (header) {
      header.remove();
    }
    if (table) {
      table.remove();
    }
    document.querySelectorAll("h2").forEach(function (h2) {
      if (h2.textContent.trim() === "Environment" || h2.textContent.trim() === "运行环境") {
        var el = h2.nextElementSibling;
        while (el && el.tagName !== "H2") {
          var next = el.nextElementSibling;
          el.remove();
          el = next;
        }
        h2.remove();
      }
    });
  }

  const textMap = new Map([
    ["Environment", "运行环境"],
    ["Summary", "摘要"],
    ["(Un)check the boxes to filter the results.", "勾选或取消勾选以筛选结果。"],
    ["Show all details", "展开全部详情"],
    ["Hide all details", "收起全部详情"],
    ["No results found. Check the filters.", "没有找到结果，请检查筛选条件。"],
    ["There are still tests running. \\nReload this page to get the latest results!", "仍有测试正在运行。\\n刷新页面以获取最新结果。"],
  ]);

  document.querySelectorAll("h2, p.filter, button, #not-found-message, .summary__reload__button div").forEach((node) => {
    const normalized = node.textContent.trim();
    if (textMap.has(normalized)) {
      node.textContent = textMap.get(normalized);
    }
  });

  const generated = document.querySelector("body > p");
  if (generated && generated.textContent.includes("Report generated on")) {
    generated.childNodes.forEach((node) => {
      if (node.nodeType === Node.TEXT_NODE) {
        node.textContent = node.textContent
          .replace("Report generated on", "报告生成时间：")
          .replace(" at ", " ")
          .replace(" by ", "，生成工具：");
      }
    });
  }

  document.querySelectorAll(".filters span").forEach((node) => {
    node.textContent = node.textContent
      .replace("Failed", "失败")
      .replace("Passed", "通过")
      .replace("Skipped", "跳过")
      .replace("Expected failures", "预期失败")
      .replace("Unexpected passes", "意外通过")
      .replace("Errors", "错误")
      .replace("Reruns", "重跑")
      .replace("Retried", "重试");
  });

  function translateResultLabels() {
    const resultMap = new Map([
      ["Passed", "通过"],
      ["Failed", "失败"],
      ["Error", "错误"],
      ["Skipped", "跳过"],
      ["Rerun", "重跑"],
      ["XFailed", "预期失败"],
      ["XPassed", "意外通过"],
    ]);
    document.querySelectorAll(".col-result").forEach((node) => {
      const normalized = node.textContent.trim();
      if (resultMap.has(normalized)) {
        node.textContent = resultMap.get(normalized);
      }
    });
  }

  function ensureQaImageModal() {
    let modal = document.getElementById("qa-image-modal");
    if (modal) {
      return modal;
    }
    modal = document.createElement("div");
    modal.id = "qa-image-modal";
    modal.style.cssText = [
      "display:none",
      "position:fixed",
      "inset:0",
      "z-index:99999",
      "background:rgba(0,0,0,.82)",
      "align-items:center",
      "justify-content:center",
      "padding:24px",
    ].join(";");
    modal.innerHTML = `
      <button type="button" data-qa-close
        style="position:fixed;right:22px;top:18px;z-index:100000;
        border:0;border-radius:4px;background:#fff;color:#222;
        padding:8px 12px;cursor:pointer;font-size:14px">关闭</button>
      <img data-qa-large-image alt="用例截图"
        style="max-width:96vw;max-height:92vh;object-fit:contain;
        box-shadow:0 12px 40px rgba(0,0,0,.35);background:#fff" />
    `;
    modal.addEventListener("click", function (event) {
      if (event.target === modal || event.target.hasAttribute("data-qa-close")) {
        modal.style.display = "none";
        modal.querySelector("[data-qa-large-image]").removeAttribute("src");
      }
    });
    document.addEventListener("keydown", function (event) {
      if (event.key === "Escape") {
        modal.style.display = "none";
        modal.querySelector("[data-qa-large-image]").removeAttribute("src");
      }
    });
    document.body.appendChild(modal);
    return modal;
  }

  function openQaImage(src) {
    if (!src || src === "about:blank") {
      return;
    }
    if (src.startsWith("data:image/")) {
      const modal = ensureQaImageModal();
      modal.querySelector("[data-qa-large-image]").src = src;
      modal.style.display = "flex";
    } else {
      window.open(src, "_blank");
    }
  }

  // ── 截图点击拦截：挂到 document 捕获阶段，只注册一次，永不因行折叠/展开重渲染而失效 ──
  // pytest-html 折叠/展开行时会销毁并重建 .media-container__viewport DOM 节点，
  // 任何挂在该节点上的监听器都会随之消失。document 永远存在，capture=true 保证
  // 我们先于 imageEl 上 pytest-html 自己的 openImg 监听器执行。
  document.addEventListener("click", function (event) {
    const img = event.target;
    if (!img || img.tagName !== "IMG") return;
    if (!img.closest(".media-container__viewport")) return;
    event.preventDefault();
    event.stopImmediatePropagation();
    if (event.detail > 1) return;
    const raw = img.getAttribute("src") || "";
    let validSrc;
    if (!raw || raw === "about:blank") {
      validSrc = img.currentSrc || "";
    } else if (raw.startsWith("data:")) {
      validSrc = raw;
    } else if (!raw.includes("://") && !raw.includes("/")) {
      validSrc = "data:image/png;base64," + raw;
    } else {
      validSrc = img.src !== "about:blank" ? img.src : (img.currentSrc || "");
    }
    openQaImage(validSrc);
  }, true);

  // 截图缩略图鼠标样式（CSS 注入，不依赖具体 DOM 节点，重渲染后自动生效）
  const _style = document.createElement("style");
  _style.textContent = ".media-container__viewport img { cursor: zoom-in; }";
  document.head.appendChild(_style);

  // MutationObserver：每次 Vue 向 DOM 写入新节点时，重新翻译结果标签并移除 Environment 区块。
  new MutationObserver(function (mutations) {
    if (mutations.some(function (m) { return m.addedNodes.length > 0; })) {
      translateResultLabels();
      removeEnvironmentSection();
    }
  }).observe(document.body, { childList: true, subtree: true });

  function polishQaDetails() {
    sessionStorage.setItem("collapsedIds", "[]");
    translateResultLabels();
    removeEnvironmentSection();
    document.querySelectorAll(".extras-row.hidden").forEach((node) => {
      node.classList.remove("hidden");
    });
    document.querySelectorAll(".col-result.collapsed").forEach((node) => {
      node.classList.remove("collapsed");
    });
    document.querySelectorAll(".logwrapper").forEach((node) => {
      node.classList.add("expanded");
    });
    document.querySelectorAll(".logexpander").forEach((node) => {
      if (!node.textContent.trim()) {
        node.textContent = "操作记录";
      }
    });
    document.querySelectorAll(".filters input[type='checkbox']").forEach(function (cb) {
      if (!cb.checked) {
        cb.click();
      }
    });
  }

  // pytest-html 渲染结果表有异步过程，这里多次执行确保通过用例的日志/截图直接展开。
  setTimeout(removeEnvironmentSection, 100);
  setTimeout(removeEnvironmentSection, 500);
  setTimeout(removeEnvironmentSection, 1200);
  setTimeout(removeEnvironmentSection, 2500);
  setTimeout(polishQaDetails, 100);
  setTimeout(polishQaDetails, 500);
  setTimeout(polishQaDetails, 1200);
  setTimeout(polishQaDetails, 2500);
});
</script>
"""


# -----------------------------------------------------------------------------
# 自定义命令行参数
# -----------------------------------------------------------------------------

def pytest_addoption(parser):
    parser.addoption(
        "--device-config",
        action="store",
        default=None,
        help="Path to the device yaml config file.",
    )
    parser.addoption(
        "--qa-screenshot-policy",
        action="store",
        default="all",
        help="Case screenshot policy: all, failed, or none.",
    )


# -----------------------------------------------------------------------------
# 全局初始化（pytest 启动时执行一次）
# -----------------------------------------------------------------------------

def pytest_configure(config):
    # 确保 reports/screenshots、reports/logs 等运行目录存在
    ensure_reports_base_dir()



# -----------------------------------------------------------------------------
# pytest-html 报告汉化 hook
# 只修改展示层文字，不改动数据层的英文 result 值，避免筛选器失效。
# -----------------------------------------------------------------------------

def pytest_html_report_title(report):
    # 设置报告页面标题，并把摘要区域的结果标签改为中文
    report.title = "UI 自动化测试报告"
    for key, label in {
        "failed": "失败",
        "passed": "通过",
        "skipped": "跳过",
        "xfailed": "预期失败",
        "xpassed": "意外通过",
        "error": "错误",
        "rerun": "重跑",
        "retried": "重试",
    }.items():
        if key in report.outcomes:
            report.outcomes[key]["label"] = label


def pytest_html_results_table_header(cells):
    # 替换结果表头为中文
    cells[:] = [
        '<th class="sortable" data-column-type="result">结果</th>',
        '<th class="sortable" data-column-type="testId">用例</th>',
        '<th class="sortable" data-column-type="duration">耗时</th>',
        "<th>详情</th>",
    ]


def pytest_html_results_table_row(report, cells):
    # cells[0]：结果列 —— 不在 Python 层修改，保持英文（Passed/Failed）供 JS 过滤器匹配；
    # 展示层翻译由 PYTEST_HTML_LOCALIZATION_SCRIPT 中的 translateResultLabels() 完成。

    # cells[1]：用例列 —— 从 nodeid 提取 pytest_id，映射为 YAML 中文标题
    match = re.search(r"\[(.+?)\]$", report.nodeid)
    if match:
        title = _CASE_TITLE_BY_PYTEST_ID.get(match.group(1))
        if title:
            cells[1] = re.sub(
                r"(<td[^>]*>).*?(</td>)",
                lambda m: f"{m.group(1)}{html.escape(title)}{m.group(2)}",
                cells[1],
                flags=re.DOTALL,
            )

    # cells[3]：详情列
    if len(cells) > 3:
        cells[3] = '<td class="col-links">下方展示日志 / 操作记录 / 截图</td>'


def pytest_html_results_table_html(report, data):
    # 把展开区域日志分区的英文标题替换为中文
    replacements = {
        "Captured stdout call": "标准输出",
        "Captured stderr call": "操作记录 / 运行日志",
        "Captured log call": "日志记录",
        "No log output captured.": "未捕获到日志输出。",
    }
    for index, line in enumerate(data):
        for source, target in replacements.items():
            line = line.replace(source, target)
        data[index] = line


def pytest_html_results_summary(prefix, summary, postfix, session):
    # 把汉化 + 展开 JS 脚本注入到报告摘要区域（实际渲染在 <head> 里）
    prefix.append(PYTEST_HTML_LOCALIZATION_SCRIPT)


# -----------------------------------------------------------------------------
# 截图辅助函数
# -----------------------------------------------------------------------------

def _screenshot_policy(item) -> str:
    """读取 --qa-screenshot-policy 参数，不合法时 fallback 到 all。"""
    value = str(item.config.getoption("--qa-screenshot-policy") or "all").strip().lower()
    if value in SCREENSHOT_POLICIES:
        return value
    warnings.warn(
        pytest.PytestWarning(
            f"Unknown --qa-screenshot-policy={value!r}; falling back to 'all'."
        )
    )
    return "all"


def _should_capture_case_screenshot(report, policy: str) -> bool:
    """判断当前 report 阶段是否应该截图。只在 call 阶段截图，setup/teardown 跳过。"""
    if report.when != "call":
        return False
    if policy == "none":
        return False
    if policy == "failed":
        return report.failed
    return True


def _screenshot_target_dir(item):
    """获取截图保存目录，优先从 runtime_config 读取，fallback 到默认路径。"""
    runtime_config = item.funcargs.get("runtime_config")
    if runtime_config is not None:
        return runtime_config.screenshot_dir
    return QA_ROOT / "reports" / "screenshots"


def _build_case_info_html(case) -> str:
    """把 YAML 用例字段拼成一个绿色信息卡片的 HTML 字符串，注入到报告展开区域顶部。"""
    steps_html = "".join(
        f"<li style='margin:3px 0'>{html.escape(step)}</li>"
        for step in case.steps
    )
    return (
        "<div style='"
        "font-size:13px;line-height:1.8;margin:0 0 12px;padding:12px 14px;"
        "background:#f0f7f0;border-left:4px solid #4caf50;border-radius:4px'>"
        f"<b>用例ID：</b>{case.case_id}&emsp;"
        f"<b>模块：</b>{html.escape(case.module)}&emsp;"
        f"<b>版本：</b>{html.escape(case.version)}<br>"
        f"<b>标题：</b>{html.escape(case.title)}<br>"
        f"<b>前置条件：</b>{html.escape(case.precondition)}<br>"
        f"<b>预期结果：</b>{html.escape(case.expected)}<br>"
        f"<b>操作步骤：</b>"
        f"<ol style='margin:4px 0 0 18px;padding:0'>{steps_html}</ol>"
        "</div>"
    )


def _attach_pytest_html_case_info(item, report, case) -> None:
    """将用例信息卡片作为 HTML extra 插入到 report.extras 最前面。
    extras 最终由 pytest-html 渲染到展开行的 .extraHTML 区域，打开即可见。
    """
    if not getattr(item.config.option, "htmlpath", None):
        return
    pytest_html = item.config.pluginmanager.getplugin("html")
    if not pytest_html:
        return
    extras = list(getattr(report, "extras", []))
    extras.insert(0, pytest_html.extras.html(_build_case_info_html(case)))
    report.extras = extras


def _attach_pytest_html_screenshot(item, report, artifact: ScreenshotArtifact) -> None:
    """将截图（PNG base64）和本地路径追加到 report.extras。
    图片由 pytest-html 的 mediaViewer 渲染为缩略图，点击可放大。
    """
    if not getattr(item.config.option, "htmlpath", None):
        return

    pytest_html = item.config.pluginmanager.getplugin("html")
    if not pytest_html:
        return

    extras = list(getattr(report, "extras", []))
    extras.append(pytest_html.extras.png(artifact.base64, name=artifact.label))
    extras.append(
        pytest_html.extras.html(
            "<div style='font-size:12px;color:#555;margin-top:4px'>"
            "本地截图："
            f"<code>{html.escape(artifact.relative_to(QA_ROOT))}</code>"
            "</div>"
        )
    )
    report.extras = extras


def _record_screenshot_error(report, error: Exception) -> None:
    """截图失败时记录警告，不抛异常，不影响用例结果。"""
    message = f"case screenshot capture failed: {error}"
    sections = getattr(report, "sections", None)
    if sections is not None:
        sections.append(("qa screenshot", message))
    warnings.warn(pytest.PytestWarning(message))


# -----------------------------------------------------------------------------
# Session 级 fixture：整个测试会话只初始化一次
# -----------------------------------------------------------------------------

@pytest.fixture(scope="session")
def runtime_config(pytestconfig):
    """加载设备配置文件，返回 RuntimeConfig 对象，全局共享。"""
    cli_value = pytestconfig.getoption("--device-config")
    return load_config(cli_value)


@pytest.fixture(scope="session")
def driver(runtime_config):
    """创建 Appium WebDriver，启动 app，测试结束后关闭 app 并退出连接。
    scope="session" 保证整个测试会话只建一次连接，避免反复初始化的耗时。
    """
    drv = create_driver(runtime_config)
    if runtime_config.bundle_id:
        try:
            drv.terminate_app(runtime_config.bundle_id)
        except Exception:
            pass
        try:
            drv.activate_app(runtime_config.bundle_id)
        except Exception:
            pass
    yield drv
    if runtime_config.bundle_id:
        try:
            drv.terminate_app(runtime_config.bundle_id)
        except Exception:
            pass
    drv.quit()


@pytest.fixture(autouse=True)
def _reset_app_per_test(request):
    """每条用例开始前重启 app 保证状态干净；第一条跳过（session driver 已启动）。"""
    if "driver" not in request.fixturenames:
        yield
        return
    if not hasattr(request.session, "_app_first_launched"):
        request.session._app_first_launched = True
        yield
        return
    drv = request.getfixturevalue("driver")
    cfg = request.getfixturevalue("runtime_config")
    if cfg.bundle_id:
        try:
            drv.terminate_app(cfg.bundle_id)
        except Exception:
            pass
        try:
            drv.activate_app(cfg.bundle_id)
        except Exception:
            pass
    yield


# -----------------------------------------------------------------------------
# 页面对象 fixture：测试函数在参数列表声明即可自动注入
# -----------------------------------------------------------------------------

@pytest.fixture
def agreement_dialog(driver, runtime_config):
    return AgreementDialog(driver, runtime_config)


@pytest.fixture
def ios_photo_picker_page(driver, runtime_config):
    return IOSPhotoPickerPage(driver, runtime_config)


@pytest.fixture
def upload_action_sheet(driver, runtime_config):
    return UploadActionSheet(driver, runtime_config)


@pytest.fixture
def onboarding_page(driver, runtime_config):
    return OnboardingPage(driver, runtime_config)


@pytest.fixture
def main_tab_page(driver, runtime_config):
    return MainTabPage(driver, runtime_config)


@pytest.fixture
def home_page(driver, runtime_config):
    return HomePage(driver, runtime_config)


@pytest.fixture
def my_works_page(driver, runtime_config):
    return MyWorksPage(driver, runtime_config)


@pytest.fixture
def home_drawer_page(driver, runtime_config):
    return HomeDrawerPage(driver, runtime_config)


@pytest.fixture
def feedback_page(driver, runtime_config):
    return FeedbackPage(driver, runtime_config)


@pytest.fixture
def legal_page(driver, runtime_config):
    return LegalPage(driver, runtime_config)


@pytest.fixture
def inspiration_page(driver, runtime_config):
    return InspirationPage(driver, runtime_config)


@pytest.fixture
def style_transform_page(driver, runtime_config):
    return StyleTransformPage(driver, runtime_config)


@pytest.fixture
def furniture_replace_page(driver, runtime_config):
    return FurnitureReplacePage(driver, runtime_config)


@pytest.fixture
def item_clear_page(driver, runtime_config):
    return ItemClearPage(driver, runtime_config)


@pytest.fixture
def interior_design_page(driver, runtime_config):
    return InteriorDesignPage(driver, runtime_config)


# -----------------------------------------------------------------------------
# pytest_runtest_makereport hook：用例执行后截图并注入报告
# -----------------------------------------------------------------------------

@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """hookwrapper=True 表示在原有 hook 前后各插一段逻辑。
    yield 之后拿到本阶段（setup/call/teardown）的执行报告。
    只在 call 阶段（用例主体执行完毕后）截图，setup 和 teardown 跳过。
    截图和用例信息卡片都追加到 report.extras，由 pytest-html 渲染到展开区域。
    """
    outcome = yield
    report = outcome.get_result()
    # 把各阶段报告挂到 item 上，方便其他 hook 读取（如 rep_call.failed）
    setattr(item, f"rep_{report.when}", report)

    if "driver" not in item.funcargs:
        return

    policy = _screenshot_policy(item)
    if not _should_capture_case_screenshot(report, policy):
        return

    # 如果用例有 case 参数（YAML 驱动的用例），先注入用例信息卡片
    case = item.funcargs.get("case")
    if case is not None:
        _attach_pytest_html_case_info(item, report, case)

    driver = item.funcargs["driver"]
    target_dir = _screenshot_target_dir(item)
    screenshot_name = f"{item.nodeid}_{report.outcome}"
    screenshot_label = {
        "passed": "用例截图 - 通过",
        "failed": "用例截图 - 失败",
        "skipped": "用例截图 - 跳过",
    }.get(report.outcome, "用例截图")
    try:
        artifact = capture_screenshot(
            driver,
            screenshot_name,
            target_dir=target_dir,
            label=screenshot_label,
        )
        _attach_pytest_html_screenshot(item, report, artifact)
    except Exception as error:  # pragma: no cover - depends on remote driver state
        _record_screenshot_error(report, error)
