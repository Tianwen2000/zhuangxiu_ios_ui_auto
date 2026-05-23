import logging
from pathlib import Path

# 统一日志工厂：每个模块/页面调用 get_logger(name) 获取专属 logger
# 同时输出到控制台和日志文件，格式固定为 时间 | 级别 | 模块名 | 消息

from core.path_helper import current_logs_dir, ensure_runtime_dirs


def get_logger(name: str, log_file: Path | None = None) -> logging.Logger:
    ensure_runtime_dirs()
    logger = logging.getLogger(name)

    # 已配置过 handler 时直接返回，避免重复添加导致日志重复输出
    if logger.handlers:
        return logger

    logger.setLevel(logging.INFO)
    logger.propagate = False

    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
    )

    # ── 控制台 handler ──────────────────────────────────────────────────────────
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    # ── 文件 handler（写入 logs/ 目录）─────────────────────────────────────────
    file_handler = logging.FileHandler(log_file or current_logs_dir() / "framework.log", encoding="utf-8")
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

    return logger
