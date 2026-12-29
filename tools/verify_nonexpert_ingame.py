"""逐项单候选可逆验证一般模式（非专家模式）局内“确认剧本设定”界面映射的脚本。

安全规程：
- 仅针对唯一 SAN14CE_SC.exe 进程，核对页属性为 MEM_COMMIT / PAGE_READWRITE / MEM_IMAGE。
- 每次只写一个 A 地址（1 字节或 4 字节），绝不修改 B 副本（+0x6F0）。
- 退出并重开局内“确认剧本设定”页面后截图，通过高亮橙红色块自动对比前后变化行。
- try/finally 恢复原值，并在关闭句柄后用新只读句柄独立读回确认。
"""

import ctypes
import datetime
import json
import sys
import time
from ctypes import wintypes as W
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
import ui_helper as uh
import verify_expert_field as vef
from repo_paths import LOGS_DIR, RUNTIME_DIR, ensure_dirs

ensure_dirs()
OUT_DIR = RUNTIME_DIR
LOG_PATH = LOGS_DIR / "nonexpert_ui_verify_log.jsonl"
# 一般模式局内确认页 5 个标签中心 x 坐标（1920x1080 物理像素）
TAB_CENTERS = [528, 701, 874, 1047, 1220]


def read_val(h, addr: int, width: int) -> int:
    """按指定字节宽度（1 或 4）读取小端无符号整数。"""
    buf = ctypes.create_string_buffer(width)
    got = ctypes.c_size_t()
    if not vef.k.ReadProcessMemory(h, addr, buf, width, ctypes.byref(got)) or got.value != width:
        raise ctypes.WinError(ctypes.get_last_error())
    return int.from_bytes(buf.raw, "little")


def write_val(h, addr: int, val: int, width: int) -> None:
    """按指定字节宽度（1 或 4）写入小端无符号整数。"""
    data = int(val).to_bytes(width, "little")
    n = ctypes.c_size_t()
    if not vef.k.WriteProcessMemory(h, addr, data, width, ctypes.byref(n)) or n.value != width:
        raise ctypes.WinError(ctypes.get_last_error())


def row_highlights(img_path: Path, n_rows: int = 9) -> list[list[int]]:
    """检测确认页每一行哪些水平区间呈现选中态（橙红高亮）。"""
    img = Image.open(img_path)
    px = img.load()
    rows = []
    for r in range(n_rows):
        cy = 195 + r * 62
        xs = []
        for x in range(770, 1500, 4):
            cr, cg, cb = px[x, cy]
            if cr > 110 and cr - cb > 60 and cg < 120:
                xs.append(x)
        # 合并为高亮中心段
        segs = []
        for x in xs:
            if not segs or x > segs[-1][-1] + 20:
                segs.append([x])
            else:
                segs[-1].append(x)
        centers = [(s[0] + s[-1]) // 2 for s in segs if len(s) >= 5]
        rows.append(centers)
    return rows


def detect_screen_nonexpert(hwnd: int) -> str:
    """判断当前位于 confirm（一般模式局内确认页）、menu（设定菜单）还是 other。"""
    img = vef._grab_img(hwnd)
    px = img.load()
    sr, sg, sb = px[865, 205]
    if sr > 190 and sg > 185 and sb > 165:
        return "menu"
    tr, tg, _ = px[528, 140]
    br, bg, bb = px[960, 1015]
    if tr > 200 and tg > 90 and br > 190 and bg > 190 and bb > 160:
        return "confirm"
    return "other"


def reopen_and_capture(hwnd: int, tab: int, img_name: str) -> tuple[Path, str]:
    """安全退出并重开局内“确认剧本设定”，切换到指定标签页截图。"""
    uh.focus_game(hwnd)
    st = detect_screen_nonexpert(hwnd)
    if st == "confirm":
        uh.press_key(0x08, 0x0E)
        for _ in range(15):
            time.sleep(0.2)
            st = detect_screen_nonexpert(hwnd)
            if st == "menu":
                break
    if st != "menu":
        raise RuntimeError(f"未能回到设定菜单，当前状态={st}")
    uh.move_and_click(959, 504, hwnd=hwnd)
    st = "menu"
    for i in range(20):
        time.sleep(0.25)
        st = detect_screen_nonexpert(hwnd)
        if st == "confirm":
            break
        if i == 6 and st == "menu":
            uh.move_and_click(959, 504, hwnd=hwnd)
    if st != "confirm":
        raise RuntimeError(f"未能重开确认剧本设定，当前状态={st}")
    if tab != 1:
        uh.move_and_click(TAB_CENTERS[tab - 1], 145, hwnd=hwnd)
        time.sleep(0.55)
    else:
        time.sleep(0.35)
    p, ts = uh.capture(hwnd, img_name)
    return Path(p), ts


def verify_one(rva: int, width: int, new_val: int, tab: int, label: str, n_rows: int, base_img: Path) -> dict:
    """对单个候选执行写 -> 重开截图 -> 比对高亮变化 -> 恢复 -> 独立读回。"""
    pid, base = vef.find_game()
    hwnd = uh.find_game_hwnd()
    addr_a = base + rva
    addr_b = addr_a + 0x6F0

    h = vef.k.OpenProcess(0x438, False, pid)
    if not h:
        raise ctypes.WinError(ctypes.get_last_error())

    mbi = vef.MBI()
    if not vef.k.VirtualQueryEx(h, addr_a, ctypes.byref(mbi), ctypes.sizeof(mbi)):
        vef.k.CloseHandle(h)
        raise ctypes.WinError(ctypes.get_last_error())
    if (mbi.State, mbi.Protect, mbi.Type) != (0x1000, 4, 0x1000000):
        vef.k.CloseHandle(h)
        raise RuntimeError(f"页属性异常: state={hex(mbi.State)} prot={hex(mbi.Protect)} type={hex(mbi.Type)}")

    orig_a = read_val(h, addr_a, width)
    orig_b = read_val(h, addr_b, width)
    rec = {
        "time_start": datetime.datetime.now().astimezone().isoformat(),
        "rva_a": hex(rva),
        "rva_b": hex(rva + 0x6F0),
        "width": width,
        "tab": tab,
        "label": label,
        "orig_a": orig_a,
        "orig_b": orig_b,
        "test_val": new_val,
    }
    try:
        write_val(h, addr_a, new_val, width)
        rec["active_a"] = read_val(h, addr_a, width)
        rec["active_b"] = read_val(h, addr_b, width)
        img_path, ts = reopen_and_capture(hwnd, tab, f"ne_verify_{label}_{rva:x}.jpg")
        rec["cap_path"] = str(img_path)
        rec["cap_time"] = ts
        rec["post_a"] = read_val(h, addr_a, width)
        rec["post_b"] = read_val(h, addr_b, width)
        before_hl = row_highlights(base_img, n_rows)
        after_hl = row_highlights(img_path, n_rows)
        changed = []
        for idx in range(n_rows):
            if before_hl[idx] != after_hl[idx]:
                changed.append({"row": idx, "before_x": before_hl[idx], "after_x": after_hl[idx]})
        rec["changed_rows"] = changed
    finally:
        cur = read_val(h, addr_a, width)
        if cur == new_val:
            write_val(h, addr_a, orig_a, width)
        elif cur != orig_a:
            rec["restore_warning"] = f"cur={cur}"
        vef.k.CloseHandle(h)

    hr = vef.k.OpenProcess(0x410, False, pid)
    try:
        ind_a = read_val(hr, addr_a, width)
        ind_b = read_val(hr, addr_b, width)
    finally:
        vef.k.CloseHandle(hr)
    rec["ind_a"] = ind_a
    rec["ind_b"] = ind_b
    rec["time_end"] = datetime.datetime.now().astimezone().isoformat()
    with LOG_PATH.open("a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    if ind_a != orig_a or ind_b != orig_b:
        raise RuntimeError(f"独立读回不一致: ({ind_a}, {ind_b}) vs ({orig_a}, {orig_b})")
    return rec


def main() -> None:
    if len(sys.argv) != 2:
        print("用法: python verify_nonexpert_ingame.py <batch_tab1|batch_tab2|batch_tab3|batch_tab4|batch_tab5>")
        sys.exit(2)
    batch = sys.argv[1]
    base_dir = OUT_DIR
    # 设定每页的 (rva, width, new_val, label)
    batches = {
        "batch_tab1": (1, 9, base_dir / "ingame_nonexpert_confirm_tab1.jpg", [
            (0x1A4BCC8, 4, 0, "t1_difficulty"),
            (0x1A4BCDC, 4, 0, "t1_event"),
            (0x1A4BD20, 4, 0, "t1_recover_wound"),
            (0x1A4BD28, 4, 1, "t1_proposal"),
            (0x1A4BD24, 4, 3, "t1_disaster"),
            (0x1A4BCD0, 4, 0, "t1_battle_death"),
            (0x1A4BCCC, 4, 2, "t1_lifespan"),
            (0x1A4BD18, 1, 0, "t1_female_b1"),
            (0x1A4BD19, 1, 0, "t1_free_city_b1"),
        ]),
        "batch_tab2": (2, 7, base_dir / "ingame_nonexpert_confirm_tab2.jpg", [
            (0x1A4BD58, 4, 0, "t2_tactics_dmg"),
            (0x1A4BD5C, 4, 1, "t2_duel"),
            (0x1A4BD60, 4, 1, "t2_surround"),
            (0x1A4BD64, 1, 1, "t2_adj_b1"),
            (0x1A4BD68, 4, 0, "t2_durability"),
            (0x1A4BD6C, 4, 1, "t2_wounded"),
            (0x1A4BD70, 4, 1, "t2_injury"),
        ]),
        "batch_tab3": (3, 7, base_dir / "ingame_nonexpert_confirm_tab3.jpg", [
            (0x1A4BD74, 4, 1, "t3_enemy_info"),
            (0x1A4BD78, 4, 0, "t3_coop"),
            (0x1A4BD7C, 4, 1, "t3_blood"),
            (0x1A4BD80, 1, 0, "t3_cutoff_b1"),
            (0x1A4BD84, 4, 1, "t3_auto_cap"),
            (0x1A4BD88, 4, 1, "t3_fire"),
            (0x1A4BD8C, 4, 1, "t3_morale"),
        ]),
        "batch_tab4": (4, 7, base_dir / "ingame_nonexpert_confirm_tab4.jpg", [
            (0x1A4BD98, 4, 0, "t4_merge"),
            (0x1A4BD9C, 4, 0, "t4_trade_days"),
            (0x1A4BDA0, 4, 1, "t4_barbarian"),
            (0x1A4BDA4, 4, 1, "t4_transport"),
            (0x1A4BDA8, 4, 1, "t4_captive"),
            (0x1A4BDAC, 4, 1, "t4_enemy_plot"),
            (0x1A4BDB0, 4, 1, "t4_enemy_release"),
        ]),
        "batch_tab5": (5, 8, base_dir / "ingame_nonexpert_confirm_tab5.jpg", [
            # 设定5 未知候选先探 +1A4BD94, +1A4BDB4, +1A4BDB8, +1A4BDBC, +1A4BDC0, +1A4BDC4, +1A4BDC8, +1A4BDCC, +1A4BDD0
            (0x1A4BD94, 4, 0, "t5_probe_bd94"),
            (0x1A4BDB4, 4, 0, "t5_probe_bdb4"),
            (0x1A4BDB8, 4, 0, "t5_probe_bdb8"),
            (0x1A4BDBC, 4, 0, "t5_probe_bdbc"),
            (0x1A4BDC0, 4, 1, "t5_probe_bdc0"),
            (0x1A4BDC4, 4, 1, "t5_probe_bdc4"),
            (0x1A4BDC8, 4, 1, "t5_probe_bdc8"),
            (0x1A4BDCC, 4, 0, "t5_probe_bdcc"),
            (0x1A4BDD0, 4, 1, "t5_probe_bdd0"),
        ]),
    }
    tab, n_rows, base_img, items = batches[batch]
    for rva, width, new_val, label in items:
        rec = verify_one(rva, width, new_val, tab, label, n_rows, base_img)
        print(f"[{label}] {rec['rva_a']} (w={width}) {rec['orig_a']}->{new_val} | changed={rec['changed_rows']} | restored=({rec['ind_a']},{rec['ind_b']})", flush=True)


if __name__ == "__main__":
    main()
