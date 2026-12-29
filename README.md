# san14ce-ct

三国志14 威力加强**传承版**（`SAN14CE_SC.exe` **1.0.2.0**）整合 Cheat Engine 表与验收工具链。

## 目录结构

| 目录 | 说明 |
|------|------|
| `tables/` | 整合表与对照用基准 CT（未改动的参考表在 `reference/`） |
| `docs/` | 逐项验收 Markdown、交接说明、静态对照报告 |
| `tools/` | 内存只读、局内确认页验收、CT 静态解析脚本 |
| `evidence/logs/` | 历史验收 jsonl 日志（已迁入） |
| `evidence/runtime/` | 新跑脚本时的截图与临时输出（默认不提交） |

## 加载 CT

1. Cheat Engine 附加进程 `SAN14CE_SC.exe`（1.0.2.0）。
2. 加载 `tables/SAN14CE传承版_整合修改表_1.0.2.0.CT`。
3. 按当前游玩模式选用对应分组：
   - **一般模式 / 非专家**：离散档位（设定 1～5）。
   - **专家模式**：精细数值（设定 1～6，步长 `0x18`）。
4. 改值后需**退出并重开**局内「确认剧本设定」页面才会刷新显示。

整合表 SHA256 见 `tables/SHA256.txt`。

## 环境

```powershell
cd H:\个人项目\san14ce-ct
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
```

脚本默认从 `tools/` 内互相引用；请在仓库根目录执行：

```powershell
python tools\verify_ct_readonly.py
python tools\audit_ct_widths.py
python tools\verify_expert_field.py <参数见脚本内说明>
```

可选环境变量 `SAN14CE_REPO`：指向仓库根目录（多副本时覆盖路径）。

## 模块关系

- **`repo_paths.py`**：统一 `tables/`、`docs/`、`evidence/` 路径。
- **`verify_ct_readonly.py`**：解析整合 CT XML，并对运行中游戏做只读 AOB/结构抽检（需游戏已启动）。
- **`verify_expert_field.py` / `verify_nonexpert_ingame.py`**：局内「确认剧本设定」单字段改动验收；日志追加到 `evidence/logs/`，截图写入 `evidence/runtime/`。
- **`audit_ct_widths.py`**：旧表与传承版合集 XML 宽度/重叠静态报告，输出覆盖 `docs/CT数据宽度静态核验.md`。
- **`independent_audit_ne/run_audit.py`**：一般模式 38 项独立复核（需游戏前台可操作）。

## 版本标签建议

游戏或 CT 有重大变更时：`git tag ct-1.0.2.0-<SHA256 前 8 位>`，与 `tables/SHA256.txt` 一致。

## 说明

- `tables/reference/` 内为对照用第三方/旧表，仅本地留存，请勿公开传播来源不明的 CT。
- 原 Steam 目录下 `SAN14_camera_work` 仍可作为历史现场；**本仓库为规范归档副本**。