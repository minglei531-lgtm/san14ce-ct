"""独立验收复核脚本：一般模式 / 非专家模式全部 38 项全量动态复核。

只读目标 CT 文件，只将截图和日志写入 independent_audit_ne 目录。
每次修改仅写单个 A（或对照实验单个 B）地址，finally 恢复并全新只读句柄读回确认。
"""

import ctypes
import datetime
import json
import sys
import time
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

TOOLS_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(TOOLS_DIR))
from repo_paths import RUNTIME_DIR, ensure_dirs

ensure_dirs()
AUDIT_DIR = RUNTIME_DIR / "independent_audit_ne"
AUDIT_DIR.mkdir(parents=True, exist_ok=True)

import ui_helper as uh
import verify_expert_field as vef
import verify_nonexpert_ingame as vni

TAB_CENTERS = [528, 701, 874, 1047, 1220]
LOG_PATH = AUDIT_DIR / "audit_results.jsonl"
EXTRA_LOG_PATH = AUDIT_DIR / "audit_extra.jsonl"
B_CTRL_LOG_PATH = AUDIT_DIR / "audit_b_control.jsonl"


def get_font(size: int = 20):
    for p in [
        r"C:\Windows\Fonts\msyh.ttc",
        r"C:\Windows\Fonts\simhei.ttf",
        r"C:\Windows\Fonts\simsun.ttc",
    ]:
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def read_bytes(h, addr: int, size: int) -> bytes:
    buf = ctypes.create_string_buffer(size)
    got = ctypes.c_size_t()
    if not vef.k.ReadProcessMemory(h, addr, buf, size, ctypes.byref(got)) or got.value != size:
        raise ctypes.WinError(ctypes.get_last_error())
    return buf.raw


def check_mbi(h, addr: int) -> dict:
    mbi = vef.MBI()
    if not vef.k.VirtualQueryEx(h, addr, ctypes.byref(mbi), ctypes.sizeof(mbi)):
        raise ctypes.WinError(ctypes.get_last_error())
    ok = (mbi.State, mbi.Protect, mbi.Type) == (0x1000, 4, 0x1000000)
    info = {
        "state": hex(mbi.State),
        "protect": hex(mbi.Protect),
        "type": hex(mbi.Type),
        "ok": ok,
    }
    if not ok:
        raise RuntimeError(f"页属性异常 addr={hex(addr)}: {info}")
    return info


def is_bad_frame(img_path: Path, expected_tab: int) -> tuple[bool, str]:
    img = Image.open(img_path)
    px = img.load()
    # 采样面板中央亮度，防止黑屏
    s, cnt = 0, 0
    for y in range(200, 700, 100):
        for x in range(450, 1450, 200):
            r, g, b = px[x, y]
            s += r + g + b
            cnt += 1
    if (s / max(1, cnt)) < 35:
        return True, "dark_frame"
    # 确认预期标签为橙红激活态
    tx = TAB_CENTERS[expected_tab - 1]
    tr, tg, tb = px[tx, 140]
    if not (tr > 170 and tr - tb > 70 and tg < 155):
        return True, f"tab_not_active({tr},{tg},{tb})"
    # 确认底部有“返回”按钮
    br, bg, bb = px[960, 1015]
    if not (br > 180 and bg > 180 and bb > 150):
        return True, f"no_return_btn({br},{bg},{bb})"
    return False, "ok"


def cap_to(hwnd: int, name: str) -> Path:
    p, _ = uh.capture(hwnd, name)
    dst = AUDIT_DIR / name
    Path(p).replace(dst)
    return dst


def reopen_to_tab(hwnd: int, tab: int, img_name: str) -> tuple[Path, str]:
    """Backspace 回设定菜单 -> 检测菜单白条 -> 点击 (960, 513) 重开 -> 切标签 -> 截图并校验。"""
    uh.focus_game(hwnd)
    st = vni.detect_screen_nonexpert(hwnd)
    if st == "confirm":
        uh.press_key(0x08, 0x0E)
        for _ in range(20):
            time.sleep(0.18)
            st = vni.detect_screen_nonexpert(hwnd)
            if st == "menu":
                break
    if st != "menu":
        raise RuntimeError(f"未能回到设定菜单，当前状态={st}")
    time.sleep(0.15)
    uh.move_and_click(960, 513, hwnd=hwnd)
    st = "menu"
    for i in range(25):
        time.sleep(0.2)
        st = vni.detect_screen_nonexpert(hwnd)
        if st == "confirm":
            break
        if i == 8 and st == "menu":
            uh.move_and_click(960, 513, hwnd=hwnd)
    if st != "confirm":
        raise RuntimeError(f"未能重开确认剧本设定，当前状态={st}")
    if tab != 1:
        uh.move_and_click(TAB_CENTERS[tab - 1], 145, hwnd=hwnd)
        time.sleep(0.55)
    else:
        time.sleep(0.35)
    dst = cap_to(hwnd, img_name)
    bad, reason = is_bad_frame(dst, tab)
    if bad:
        # 补拍一次：先重切标签再拍
        uh.move_and_click(TAB_CENTERS[tab - 1], 145, hwnd=hwnd)
        time.sleep(0.7)
        dst = cap_to(hwnd, img_name)
        bad, reason = is_bad_frame(dst, tab)
        if bad:
            raise RuntimeError(f"截图校验失败 ({reason}): {dst}")
    ts = datetime.datetime.now().astimezone().isoformat()
    return dst, ts


def detect_row_highlights(img_path: Path, n_rows: int = 9) -> list[list[int]]:
    img = Image.open(img_path)
    px = img.load()
    rows = []
    for r in range(n_rows):
        # 采样按钮下部纯橙红底带（避开中间亮黄文字），更稳定识别选中档位
        cy = 206 + r * 62
        xs = []
        for x in range(770, 1500, 4):
            cr, cg, cb = px[x, cy]
            if cr > 110 and cr - cb > 60 and cg < 120:
                xs.append(x)
        segs = []
        for x in xs:
            if not segs or x > segs[-1][-1] + 20:
                segs.append([x])
            else:
                segs[-1].append(x)
        centers = [(s[0] + s[-1]) // 2 for s in segs if len(s) >= 5]
        rows.append(centers)
    return rows


def test_single_entry(
    pid: int,
    base: int,
    hwnd: int,
    entry: dict,
    test_val: int,
    img_name: str,
    base_img: Path,
    n_rows: int,
    write_b_only: bool = False,
) -> dict:
    rva_a = entry["rva"]
    rva_b = rva_a + 0x6F0
    target_rva = rva_b if write_b_only else rva_a
    width = entry["width"]
    addr_a = base + rva_a
    addr_b = base + rva_b
    target_addr = base + target_rva

    h = vef.k.OpenProcess(0x438, False, pid)
    if not h:
        raise ctypes.WinError(ctypes.get_last_error())

    mbi_info = None
    orig_a = orig_b = None
    rec = {
        "time_start": datetime.datetime.now().astimezone().isoformat(),
        "id": entry["id"],
        "tab": entry["tab"],
        "desc": entry["desc"],
        "vtype": entry["vtype"],
        "width": width,
        "rva_a": f"0x{rva_a:X}",
        "rva_b": f"0x{rva_b:X}",
        "target": "B" if write_b_only else "A",
        "target_rva": f"0x{target_rva:X}",
        "test_val": test_val,
    }
    try:
        mbi_info = check_mbi(h, target_addr)
        rec["mbi"] = mbi_info
        orig_a = vni.read_val(h, addr_a, width)
        orig_b = vni.read_val(h, addr_b, width)
        rec["orig_a"] = orig_a
        rec["orig_b"] = orig_b
        orig_target = orig_b if write_b_only else orig_a

        if rva_a in (0x1A4BD18, 0x1A4BD19):
            rec["bd18_before"] = list(read_bytes(h, base + 0x1A4BD18, 4))

        vni.write_val(h, target_addr, test_val, width)
        rec["after_write_a"] = vni.read_val(h, addr_a, width)
        rec["after_write_b"] = vni.read_val(h, addr_b, width)
        if rva_a in (0x1A4BD18, 0x1A4BD19):
            rec["bd18_during"] = list(read_bytes(h, base + 0x1A4BD18, 4))

        img_path, ts = reopen_to_tab(hwnd, entry["tab"], img_name)
        rec["cap_path"] = str(img_path)
        rec["cap_time"] = ts
        rec["post_cap_a"] = vni.read_val(h, addr_a, width)
        rec["post_cap_b"] = vni.read_val(h, addr_b, width)

        bh = detect_row_highlights(base_img, n_rows)
        ah = detect_row_highlights(img_path, n_rows)
        changed = []
        for idx in range(n_rows):
            if bh[idx] != ah[idx]:
                changed.append({"row": idx, "before_x": bh[idx], "after_x": ah[idx]})
        rec["changed_rows"] = changed
    finally:
        if orig_a is not None:
            orig_target = orig_b if write_b_only else orig_a
            cur = vni.read_val(h, target_addr, width)
            if cur != orig_target:
                vni.write_val(h, target_addr, orig_target, width)
            rec["restored_same_handle"] = vni.read_val(h, target_addr, width)
        vef.k.CloseHandle(h)

    hr = vef.k.OpenProcess(0x410, False, pid)
    if not hr:
        raise ctypes.WinError(ctypes.get_last_error())
    try:
        ind_a = vni.read_val(hr, addr_a, width)
        ind_b = vni.read_val(hr, addr_b, width)
        if rva_a in (0x1A4BD18, 0x1A4BD19):
            rec["bd18_restored"] = list(read_bytes(hr, base + 0x1A4BD18, 4))
    finally:
        vef.k.CloseHandle(hr)

    rec["ind_a"] = ind_a
    rec["ind_b"] = ind_b
    rec["restored_ok"] = (ind_a == orig_a and ind_b == orig_b)
    rec["time_end"] = datetime.datetime.now().astimezone().isoformat()
    if not rec["restored_ok"]:
        raise RuntimeError(f"独立读回恢复失败 ID={entry['id']}: ({ind_a},{ind_b}) vs ({orig_a},{orig_b})")
    return rec


def choose_default_test_val(orig_val: int, enum_map: dict) -> int:
    keys = sorted(int(k) for k in enum_map.keys())
    # 优先选明确不同的另一档位（若原值不是0，选0；否则选1）
    if 0 in keys and orig_val != 0:
        return 0
    for k in keys:
        if k != orig_val:
            return k
    raise RuntimeError(f"无可用测试值 orig={orig_val} keys={keys}")


def build_tab_montage(tab: int, base_img: Path, records: list[dict], out_name: str, n_rows: int) -> Path:
    """将基线图与每条改动图的表格区域拼成清晰带中文标注的对比图。"""
    crop_box = (380, 160, 1525, 165 + n_rows * 62 + 12)
    cw = crop_box[2] - crop_box[0]
    ch = crop_box[3] - crop_box[1]
    hdr_h = 34
    panels = [("基线（全部原值）", base_img)]
    for r in records:
        short_desc = r["desc"].split("（")[0]
        tag = f"[{'B' if r['target']=='B' else 'A'}] ID{r['id']} {r['target_rva']} ({r['vtype']}) {short_desc} : {r['orig_a'] if r['target']=='A' else r['orig_b']}→{r['test_val']} | Δ行={[c['row'] for c in r['changed_rows']]}"
        panels.append((tag, Path(r["cap_path"])))

    cols = 2
    rows_grid = (len(panels) + cols - 1) // cols
    canvas = Image.new("RGB", (cols * (cw + 12) + 12, rows_grid * (ch + hdr_h + 12) + 12), (24, 24, 28))
    draw = ImageDraw.Draw(canvas)
    font = get_font(19)
    for i, (label, path) in enumerate(panels):
        c = i % cols
        rr = i // cols
        ox = 12 + c * (cw + 12)
        oy = 12 + rr * (ch + hdr_h + 12)
        draw.rectangle([ox, oy, ox + cw, oy + hdr_h], fill=(55, 42, 32) if i == 0 else (40, 48, 60))
        draw.text((ox + 8, oy + 5), label, fill=(255, 240, 200), font=font)
        im = Image.open(path).crop(crop_box)
        canvas.paste(im, (ox, oy + hdr_h))
    out = AUDIT_DIR / out_name
    canvas.save(out, quality=92)
    return out


def cmd_tab(tab_num: int):
    ct_data = json.loads((AUDIT_DIR / "ct_nonexpert_entries.json").read_text(encoding="utf-8"))
    snap = json.loads((AUDIT_DIR / "snapshot_before.json").read_text(encoding="utf-8"))
    entries = [e for e in ct_data["entries"] if e["tab"] == tab_num]
    n_rows = len(entries)
    base_img = AUDIT_DIR / f"baseline_tab{tab_num}.jpg"
    pid, base = vef.find_game()
    hwnd = uh.find_game_hwnd()
    recs = []
    for e in entries:
        orig_a = snap["orig_vals"][str(e["id"])]["a"]
        tv = choose_default_test_val(orig_a, e["enum"])
        img_name = f"t{tab_num}_id{e['id']}_{e['rva']:x}_v{tv}.jpg"
        rec = test_single_entry(pid, base, hwnd, e, tv, img_name, base_img, n_rows)
        recs.append(rec)
        with LOG_PATH.open("a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        print(
            f"Tab{tab_num} ID{e['id']:2d} {rec['rva_a']} w={rec['width']} "
            f"{rec['orig_a']}->{tv} changed={[c['row'] for c in rec['changed_rows']]} "
            f"restored=({rec['ind_a']},{rec['ind_b']})",
            flush=True,
        )
    m = build_tab_montage(tab_num, base_img, recs, f"montage_tab{tab_num}.jpg", n_rows)
    print(f"MONTAGE: {m}", flush=True)


def cmd_extra():
    ct_data = json.loads((AUDIT_DIR / "ct_nonexpert_entries.json").read_text(encoding="utf-8"))
    by_id = {e["id"]: e for e in ct_data["entries"]}
    # 关键多档位抽查：含提示点名 6 项 + 额外高/低档位
    plan = [
        (6, 4),   # 难易度=4 顶级
        (10, 0),  # 灾害=0 少
        (12, 0),  # 寿命=0 史实
        (8, 1),   # 恢复伤兵=1 标准
        (11, 1),  # 战死=1 标准
        (18, 2),  # 邻接区域效果=2 大
        (19, 2),  # 恢复耐久=2 大
        (25, 2),  # 截断兵站效果=2 大
        (33, 2),  # 俘虏=2 无
        (36, 2),  # 名胜效果=2 大
        (37, 2),  # 名胜投资的执行费用=2 多
        (42, 2),  # 军情获得=2 多
    ]
    pid, base = vef.find_game()
    hwnd = uh.find_game_hwnd()
    recs = []
    tab_counts = {1: 9, 2: 7, 3: 7, 4: 7, 5: 8}
    for eid, tv in plan:
        e = by_id[eid]
        t = e["tab"]
        n_rows = tab_counts[t]
        base_img = AUDIT_DIR / f"baseline_tab{t}.jpg"
        img_name = f"extra_id{eid}_{e['rva']:x}_v{tv}.jpg"
        rec = test_single_entry(pid, base, hwnd, e, tv, img_name, base_img, n_rows)
        recs.append(rec)
        with EXTRA_LOG_PATH.open("a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        print(
            f"EXTRA ID{eid:2d} Tab{t} {rec['rva_a']} {rec['orig_a']}->{tv} "
            f"changed={[c['row'] for c in rec['changed_rows']]} restored=({rec['ind_a']},{rec['ind_b']})",
            flush=True,
        )
    # 拼成一张总览对比图（每格独立裁切该项行 + 上下少量上下文，并附上标签名和档位文字）
    cw, ch = 1145, 160
    hdr_h = 34
    cols = 2
    rows_grid = (len(recs) + cols - 1) // cols
    canvas = Image.new("RGB", (cols * (cw + 12) + 12, rows_grid * (ch + hdr_h + 12) + 12), (24, 24, 28))
    draw = ImageDraw.Draw(canvas)
    font = get_font(19)
    for i, r in enumerate(recs):
        row_idx = r["changed_rows"][0]["row"] if r["changed_rows"] else 0
        cy = 195 + row_idx * 62
        y1 = max(125, cy - 80)
        y2 = min(760, y1 + ch)
        c = i % cols
        rr = i // cols
        ox = 12 + c * (cw + 12)
        oy = 12 + rr * (ch + hdr_h + 12)
        short = r["desc"].split("（")[0]
        label = f"EXTRA ID{r['id']} Tab{r['tab']} {r['rva_a']} {short}: {r['orig_a']}→{r['test_val']} | Δ行={[x['row'] for x in r['changed_rows']]}"
        draw.rectangle([ox, oy, ox + cw, oy + hdr_h], fill=(52, 42, 62))
        draw.text((ox + 8, oy + 5), label, fill=(255, 240, 200), font=font)
        im = Image.open(r["cap_path"]).crop((380, y1, 1525, y2))
        canvas.paste(im, (ox, oy + hdr_h))
    out = AUDIT_DIR / "montage_extra.jpg"
    canvas.save(out, quality=92)
    print(f"MONTAGE: {out}", flush=True)


def cmd_b_control():
    ct_data = json.loads((AUDIT_DIR / "ct_nonexpert_entries.json").read_text(encoding="utf-8"))
    by_id = {e["id"]: e for e in ct_data["entries"]}
    plan = [
        (6, 0),   # 难易度 B 镜像 +1A4C3B8: 2 -> 0 (初级)
        (42, 2),  # 军情获得 B 镜像 +1A4C4BC: 1 -> 2 (多)
    ]
    tab_counts = {1: 9, 2: 7, 3: 7, 4: 7, 5: 8}
    pid, base = vef.find_game()
    hwnd = uh.find_game_hwnd()
    recs = []
    for eid, tv in plan:
        e = by_id[eid]
        t = e["tab"]
        n_rows = tab_counts[t]
        base_img = AUDIT_DIR / f"baseline_tab{t}.jpg"
        img_name = f"bctrl_id{eid}_{e['rva']+0x6F0:x}_v{tv}.jpg"
        rec = test_single_entry(pid, base, hwnd, e, tv, img_name, base_img, n_rows, write_b_only=True)
        recs.append(rec)
        with B_CTRL_LOG_PATH.open("a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        print(
            f"BCTRL ID{eid:2d} Tab{t} target={rec['target_rva']} B:{rec['orig_b']}->{tv} (A={rec['orig_a']}) "
            f"changed={rec['changed_rows']} restored=({rec['ind_a']},{rec['ind_b']})",
            flush=True,
        )
    # 拼对比图（含对应标签基线与 B 改动后）
    panels = []
    for r in recs:
        t = r["tab"]
        n_rows = tab_counts[t]
        crop_box = (380, 160, 1525, 165 + n_rows * 62 + 12)
        short = r["desc"].split("（")[0]
        panels.append((f"Tab{t} 基线 (A={r['orig_a']}, B={r['orig_b']})", AUDIT_DIR / f"baseline_tab{t}.jpg", crop_box))
        panels.append((f"Tab{t} 仅改B {r['target_rva']} {short}: B {r['orig_b']}→{r['test_val']} (A不变) | Δ行={r['changed_rows']}", Path(r["cap_path"]), crop_box))
    cw = 1145
    row_hs = [p[2][3] - p[2][1] for p in panels]
    hdr_h = 34
    y_offsets = [12, 12 + max(row_hs[0], row_hs[1]) + hdr_h + 12]
    total_h = y_offsets[1] + max(row_hs[2], row_hs[3]) + hdr_h + 12
    canvas = Image.new("RGB", (2 * (cw + 12) + 12, total_h), (24, 24, 28))
    draw = ImageDraw.Draw(canvas)
    font = get_font(19)
    for i, (label, path, box) in enumerate(panels):
        c = i % 2
        rr = i // 2
        ox = 12 + c * (cw + 12)
        oy = y_offsets[rr]
        draw.rectangle([ox, oy, ox + cw, oy + hdr_h], fill=(55, 42, 32) if c == 0 else (70, 38, 38))
        draw.text((ox + 8, oy + 5), label, fill=(255, 240, 200), font=font)
        im = Image.open(path).crop(box)
        canvas.paste(im, (ox, oy + hdr_h))
    out = AUDIT_DIR / "montage_b_control.jpg"
    canvas.save(out, quality=92)
    print(f"MONTAGE: {out}", flush=True)


def cmd_diff():
    before = json.loads((AUDIT_DIR / "snapshot_before.json").read_text(encoding="utf-8"))
    pid, base = vef.find_game()
    hwnd = uh.find_game_hwnd()
    hr = vef.k.OpenProcess(0x410, False, pid)
    assert hr, ctypes.WinError(ctypes.get_last_error())
    try:
        a_start, a_len = 0x1A4BCC8, 0x110
        b_start, b_len = 0x1A4C3B8, 0x110
        after_a = read_bytes(hr, base + a_start, a_len)
        after_b = read_bytes(hr, base + b_start, b_len)
        bd18 = read_bytes(hr, base + 0x1A4BD18, 4)
    finally:
        vef.k.CloseHandle(hr)

    bef_a = bytes.fromhex(before["a_hex"])
    bef_b = bytes.fromhex(before["b_hex"])
    diffs_a = [
        {"rva": f"0x{a_start + i:X}", "before": bef_a[i], "after": after_a[i]}
        for i in range(a_len)
        if bef_a[i] != after_a[i]
    ]
    diffs_b = [
        {"rva": f"0x{b_start + i:X}", "before": bef_b[i], "after": after_b[i]}
        for i in range(b_len)
        if bef_b[i] != after_b[i]
    ]
    after = {
        "time": datetime.datetime.now().astimezone().isoformat(),
        "pid": pid,
        "base": hex(base),
        "a_range": before["a_range"],
        "a_hex": after_a.hex().upper(),
        "b_range": before["b_range"],
        "b_hex": after_b.hex().upper(),
        "bd18_bd1b_bytes": list(bd18),
        "bd18_bd1b_hex": bd18.hex().upper(),
        "diffs_a": diffs_a,
        "diffs_b": diffs_b,
        "zero_diff": (len(diffs_a) == 0 and len(diffs_b) == 0),
    }
    (AUDIT_DIR / "snapshot_after_diff.json").write_text(json.dumps(after, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"diffs_a": diffs_a, "diffs_b": diffs_b, "bd18_bd1b": list(bd18), "zero_diff": after["zero_diff"]}, ensure_ascii=False))

    # 确保停在一般模式确认页（设定 1）
    uh.focus_game(hwnd)
    uh.move_and_click(TAB_CENTERS[0], 145, hwnd=hwnd)
    time.sleep(0.4)
    p = cap_to(hwnd, "final_state_tab1.jpg")
    print(f"FINAL_SCREEN: {p} state={vni.detect_screen_nonexpert(hwnd)}")


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "tab":
        cmd_tab(int(sys.argv[2]))
    elif cmd == "extra":
        cmd_extra()
    elif cmd == "bctrl":
        cmd_b_control()
    elif cmd == "diff":
        cmd_diff()
    else:
        raise SystemExit(f"未知命令: {cmd}")
