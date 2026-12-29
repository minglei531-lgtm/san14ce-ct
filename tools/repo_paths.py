# -*- coding: utf-8 -*-
"""仓库路径常量；可用环境变量 SAN14CE_REPO 覆盖仓库根目录。"""

import os
from pathlib import Path

REPO_ROOT = Path(os.environ.get("SAN14CE_REPO", Path(__file__).resolve().parent.parent))
TABLES_DIR = REPO_ROOT / "tables"
DOCS_DIR = REPO_ROOT / "docs"
TOOLS_DIR = REPO_ROOT / "tools"
EVIDENCE_DIR = REPO_ROOT / "evidence"
LOGS_DIR = EVIDENCE_DIR / "logs"
RUNTIME_DIR = EVIDENCE_DIR / "runtime"

INTEGRATED_CT = TABLES_DIR / "SAN14CE传承版_整合修改表_1.0.2.0.CT"


def ensure_dirs() -> None:
    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    RUNTIME_DIR.mkdir(parents=True, exist_ok=True)