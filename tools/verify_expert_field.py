"""逐项单候选可逆验证专家模式“确认剧本设定”界面映射的脚本。

安全规程：
- 仅针对唯一 SAN14CE_SC.exe 进程，核对页属性为 MEM_COMMIT / PAGE_READWRITE / MEM_IMAGE。
- 每次只写一个 4 字节 A 地址，绝不修改 B 副本。
- 退出并重开“确认剧本设定”页面后截图，前后记录实时内存读数。
- try/finally 恢复原值，并在关闭句柄后用新句柄独立读回确认。
"""

import argparse
import ctypes
import datetime
import json
import sys
import time
from ctypes import wintypes as W
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import ui_helper as uh
from repo_paths import LOGS_DIR, RUNTIME_DIR, ensure_dirs

ensure_dirs()
OUT_DIR = RUNTIME_DIR
LOG_PATH = LOGS_DIR / "expert_ui_verify_log.jsonl"
TAB_CENTERS = [528, 701, 874, 1047, 1220, 1393]

k = ctypes.WinDLL("kernel32", use_last_error=True)


class PE32(ctypes.Structure):
    _fields_ = [
        ("size", W.DWORD),
        ("cnt", W.DWORD),
        ("pid", W.DWORD),
        ("heap", ctypes.c_size_t),
        ("mod", W.DWORD),
        ("threads", W.DWORD),
        ("ppid", W.DWORD),
        ("pri", W.LONG),
        ("flags", W.DWORD),
        ("exe", W.WCHAR * 260),
    ]


class MOD(ctypes.Structure):
    _fields_ = [
        ("size", W.DWORD),
        ("mid", W.DWORD),
        ("pid", W.DWORD),
        ("g", W.DWORD),
        ("p", W.DWORD),
        ("base", ctypes.POINTER(W.BYTE)),
        ("len", W.DWORD),
        ("h", W.HMODULE),
        ("name", W.WCHAR * 256),
        ("path", W.WCHAR * 260),
    ]


class MBI(ctypes.Structure):
    _fields_ = [
        ("BaseAddress", ctypes.c_void_p),
        ("AllocationBase", ctypes.c_void_p),
        ("AllocationProtect", W.DWORD),
        ("PartitionId", W.WORD),
        ("RegionSize", ctypes.c_size_t),
        ("State", W.DWORD),
        ("Protect", W.DWORD),
        ("Type", W.DWORD),
    ]


k.CreateToolhelp32Snapshot.argtypes = [W.DWORD, W.DWORD]
k.CreateToolhelp32Snapshot.restype = W.HANDLE
k.Process32FirstW.argtypes = k.Process32NextW.argtypes = [W.HANDLE, ctypes.POINTER(PE32)]
k.Module32FirstW.argtypes = k.Module32NextW.argtypes = [W.HANDLE, ctypes.POINTER(MOD)]
k.CloseHandle.argtypes = [W.HANDLE]
k.OpenProcess.argtypes = [W.DWORD, W.BOOL, W.DWORD]
k.OpenProcess.restype = W.HANDLE
k.ReadProcessMemory.argtypes = [
    W.HANDLE,
    ctypes.c_void_p,
    ctypes.c_void_p,
    ctypes.c_size_t,
    ctypes.POINTER(ctypes.c_size_t),
]
k.WriteProcessMemory.argtypes = [
    W.HANDLE,
    ctypes.c_void_p,
    ctypes.c_void_p,
    ctypes.c_size_t,
    ctypes.POINTER(ctypes.c_size_t),
]
k.VirtualQueryEx.argtypes = [W.HANDLE, ctypes.c_void_p, ctypes.POINTER(MBI), ctypes.c_size_t]
k.VirtualQueryEx.restype = ctypes.c_size_t


def find_game() -> tuple[int, int]:
    """定位唯一 SAN14CE_SC.exe 的 PID 与主模块基址。"""
    s = k.CreateToolhelp32Snapshot(2, 0)
    p = PE32()
    p.size = ctypes.sizeof(p)
    found = []
    ok = k.Process32FirstW(s, ctypes.byref(p))
    while ok:
        if p.exe.lower() == "san14ce_sc.exe":
            found.append(p.pid)
        ok = k.Process32NextW(s, ctypes.byref(p))
    k.CloseHandle(s)
    if len(found) != 1:
        raise RuntimeError(f"预期 1 个游戏进程，实际找到 {len(found)}")
    pid = found[0]
    s = k.CreateToolhelp32Snapshot(0x18, pid)
    m = MOD()
    m.size = ctypes.sizeof(m)
    mods = []
    ok = k.Module32FirstW(s, ctypes.byref(m))
    while ok:
        if m.name.lower() == "san14ce_sc.exe":
            mods.append((ctypes.cast(m.base, ctypes.c_void_p).value, m.len))
        ok = k.Module32NextW(s, ctypes.byref(m))
    k.CloseHandle(s)
    if len(mods) != 1:
        raise RuntimeError("主模块不唯一")
    return pid, mods[0][0]


def read_u32(h, addr: int) -> int:
    buf = ctypes.create_string_buffer(4)
    got = ctypes.c_size_t()
    if not k.ReadProcessMemory(h, addr, buf, 4, ctypes.byref(got)) or got.value != 4:
        raise ctypes.WinError(ctypes.get_last_error())
    return int.from_bytes(buf.raw, "little")


def write_u32(h, addr: int, val: int) -> None:
    data = int(val).to_bytes(4, "little")
    n = ctypes.c_size_t()
    if not k.WriteProcessMemory(h, addr, data, 4, ctypes.byref(n)) or n.value != 4:
        raise ctypes.WinError(ctypes.get_last_error())


def _grab_img(hwnd: int):
    import win32gui, win32ui
    from PIL import Image
    l, t, r, b = win32gui.GetWindowRect(hwnd)
    w, h = r - l, b - t
    dc = win32gui.GetWindowDC(hwnd)
    mfc = win32ui.CreateDCFromHandle(dc)
    sdc = mfc.CreateCompatibleDC()
    bmp = win32ui.CreateBitmap()
    bmp.CreateCompatibleBitmap(mfc, w, h)
    sdc.SelectObject(bmp)
    ctypes.windll.user32.PrintWindow(hwnd, sdc.GetSafeHdc(), 2)
    info = bmp.GetInfo()
    bits = bmp.GetBitmapBits(True)
    img = Image.frombuffer("RGB", (info["bmWidth"], info["bmHeight"]), bits, "raw", "BGRX", 0, 1)
    win32gui.DeleteObject(bmp.GetHandle())
    sdc.DeleteDC()
    mfc.DeleteDC()
    win32gui.ReleaseDC(hwnd, dc)
    return img


def detect_screen(hwnd: int) -> str:
    """用特征像素判断当前位于 confirm（确认剧本设定）、menu（设定菜单）还是 other。"""
    img = _grab_img(hwnd)
    px = img.load()
    # 设定菜单第一个按钮“保存”左侧 (865, 205) 为亮米色
    s_r, s_g, s_b = px[865, 205]
    menu_btn = s_r > 190 and s_g > 185 and s_b > 165
    # 确认页“设定1”标签中心 (528, 140) 为米白(241,237,200)或橙红(228,107,60)，且有底部返回按钮
    t_r, t_g, t_b = px[528, 140]
    b_r, b_g, b_b = px[960, 1015]
    has_ret = b_r > 190 and b_g > 190 and b_b > 160
    has_tab = t_r > 200 and t_g > 90
    if menu_btn:
        return "menu"
    if has_tab and has_ret:
        return "confirm"
    return "other"


def reopen_and_capture(hwnd: int, tab: int, img_name: str) -> tuple[str, str]:
    """根据当前画面状态安全退出并重开“确认剧本设定”，再切到目标标签页截图。"""
    uh.focus_game(hwnd)
    st = detect_screen(hwnd)
    if st == "confirm":
        uh.press_key(0x08, 0x0E)
        for _ in range(15):
            time.sleep(0.2)
            st = detect_screen(hwnd)
            if st == "menu":
                break
    if st != "menu":
        raise RuntimeError(f"未能回到设定菜单，当前状态={st}")
    uh.move_and_click(959, 504, hwnd=hwnd)  # 点击“确认剧本设定”
    st = "menu"
    for i in range(20):
        time.sleep(0.25)
        st = detect_screen(hwnd)
        if st == "confirm":
            break
        if i == 6 and st == "menu":
            uh.move_and_click(959, 504, hwnd=hwnd)
    if st != "confirm":
        raise RuntimeError(f"未能打开确认剧本设定页面，当前状态={st}")
    if tab != 1:
        uh.move_and_click(TAB_CENTERS[tab - 1], 145, hwnd=hwnd)
        time.sleep(0.6)
    else:
        time.sleep(0.35)
    p, ts = uh.capture(hwnd, img_name)
    return str(p), ts


def independent_read(pid: int, addr_a: int, addr_b: int) -> tuple[int, int]:
    """使用全新只读句柄独立读回 A/B。"""
    hr = k.OpenProcess(0x410, False, pid)
    if not hr:
        raise ctypes.WinError(ctypes.get_last_error())
    try:
        return read_u32(hr, addr_a), read_u32(hr, addr_b)
    finally:
        k.CloseHandle(hr)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("rva", help="A 候选十六进制偏移，如 1a4beac")
    ap.add_argument("new_val", type=int, help="临时写入的 4 字节整数值")
    ap.add_argument("tab", type=int, help="专家模式标签页 1..6")
    ap.add_argument("label", help="结果命名标签（仅英数字下划线）")
    args = ap.parse_args()

    rva = int(args.rva, 16)
    pid, base = find_game()
    hwnd = uh.find_game_hwnd()
    addr_a = base + rva
    addr_b = addr_a + 0x6F0

    h = k.OpenProcess(0x438, False, pid)
    if not h:
        raise ctypes.WinError(ctypes.get_last_error())

    mbi = MBI()
    if not k.VirtualQueryEx(h, addr_a, ctypes.byref(mbi), ctypes.sizeof(mbi)):
        k.CloseHandle(h)
        raise ctypes.WinError(ctypes.get_last_error())
    if (mbi.State, mbi.Protect, mbi.Type) != (0x1000, 4, 0x1000000):
        k.CloseHandle(h)
        raise RuntimeError(f"页属性异常: state={hex(mbi.State)} prot={hex(mbi.Protect)} type={hex(mbi.Type)}")

    orig_a = read_u32(h, addr_a)
    orig_b = read_u32(h, addr_b)
    record = {
        "time_start": datetime.datetime.now().astimezone().isoformat(),
        "pid": pid,
        "base": hex(base),
        "rva_a": hex(rva),
        "rva_b": hex(rva + 0x6F0),
        "label": args.label,
        "tab": args.tab,
        "orig_a": orig_a,
        "orig_b": orig_b,
        "test_val": args.new_val,
    }
    try:
        write_u32(h, addr_a, args.new_val)
        record["active_after_write_a"] = read_u32(h, addr_a)
        record["active_after_write_b"] = read_u32(h, addr_b)
        img_name = f"verify_{args.label}_{rva:x}.jpg"
        record["pre_cap_a"] = read_u32(h, addr_a)
        img_path, ts = reopen_and_capture(hwnd, args.tab, img_name)
        record["cap_path"] = img_path
        record["cap_time"] = ts
        record["post_cap_a"] = read_u32(h, addr_a)
        record["post_cap_b"] = read_u32(h, addr_b)
    finally:
        cur = read_u32(h, addr_a)
        if cur == args.new_val:
            write_u32(h, addr_a, orig_a)
        elif cur != orig_a:
            record["restore_warning"] = f"cur={cur}"
        record["restored_same_handle_a"] = read_u32(h, addr_a)
        k.CloseHandle(h)

    ind_a, ind_b = independent_read(pid, addr_a, addr_b)
    record["independent_read_a"] = ind_a
    record["independent_read_b"] = ind_b
    record["time_end"] = datetime.datetime.now().astimezone().isoformat()

    with LOG_PATH.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")
    print(json.dumps(record, ensure_ascii=False))
    if ind_a != orig_a or ind_b != orig_b:
        raise RuntimeError(f"独立读回不一致: ({ind_a}, {ind_b}) vs ({orig_a}, {orig_b})")


if __name__ == "__main__":
    main()
