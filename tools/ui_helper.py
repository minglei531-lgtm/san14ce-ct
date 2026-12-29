"""三国志14传承版窗口截图与基础输入辅助工具（物理像素 DPI-aware）。"""

import ctypes
import datetime
import time
from ctypes import wintypes
from pathlib import Path

import win32api
import win32con
import win32gui
import win32ui
from PIL import Image

try:
    ctypes.windll.shcore.SetProcessDpiAwareness(2)
except Exception:
    pass

from repo_paths import RUNTIME_DIR, ensure_dirs

ensure_dirs()
OUT_DIR = RUNTIME_DIR

u = ctypes.WinDLL("user32", use_last_error=True)


class MOUSEINPUT(ctypes.Structure):
    _fields_ = [
        ("dx", wintypes.LONG),
        ("dy", wintypes.LONG),
        ("mouseData", wintypes.DWORD),
        ("dwFlags", wintypes.DWORD),
        ("time", wintypes.DWORD),
        ("dwExtraInfo", ctypes.c_size_t),
    ]


class KEYBDINPUT(ctypes.Structure):
    _fields_ = [
        ("wVk", wintypes.WORD),
        ("wScan", wintypes.WORD),
        ("dwFlags", wintypes.DWORD),
        ("time", wintypes.DWORD),
        ("dwExtraInfo", ctypes.c_size_t),
    ]


class HARDWAREINPUT(ctypes.Structure):
    _fields_ = [
        ("uMsg", wintypes.DWORD),
        ("wParamL", wintypes.WORD),
        ("wParamH", wintypes.WORD),
    ]


class INPUTUNION(ctypes.Union):
    _fields_ = [("mi", MOUSEINPUT), ("ki", KEYBDINPUT), ("hi", HARDWAREINPUT)]


class INPUT(ctypes.Structure):
    _fields_ = [("type", wintypes.DWORD), ("u", INPUTUNION)]


def find_game_hwnd() -> int:
    """查找可见的游戏主窗口句柄。"""
    found = []

    def cb(hwnd, _):
        if win32gui.IsWindowVisible(hwnd):
            title = win32gui.GetWindowText(hwnd)
            if "三国志14 威力加强传承版套装" in title:
                found.append(hwnd)
        return True

    win32gui.EnumWindows(cb, None)
    if len(found) != 1:
        raise RuntimeError(f"预期找到 1 个游戏窗口，实际找到 {len(found)} 个")
    return found[0]


def focus_game(hwnd: int) -> None:
    """将游戏窗口切至前台。"""
    u.keybd_event(0x12, 0x38, 0, 0)
    u.keybd_event(0x12, 0x38, 2, 0)
    u.ShowWindow(hwnd, 9)
    u.SetForegroundWindow(hwnd)
    u.BringWindowToTop(hwnd)
    time.sleep(0.2)


def capture(hwnd: int, filename: str) -> tuple[Path, str]:
    """后台截取完整物理分辨率的游戏窗口画面并返回路径及本地 ISO 时间。"""
    l, t, r, b = win32gui.GetWindowRect(hwnd)
    w, h = r - l, b - t
    hwnd_dc = win32gui.GetWindowDC(hwnd)
    mfc_dc = win32ui.CreateDCFromHandle(hwnd_dc)
    save_dc = mfc_dc.CreateCompatibleDC()
    bmp = win32ui.CreateBitmap()
    bmp.CreateCompatibleBitmap(mfc_dc, w, h)
    save_dc.SelectObject(bmp)
    u.PrintWindow(hwnd, save_dc.GetSafeHdc(), 2)
    ts = datetime.datetime.now().astimezone().isoformat()
    info = bmp.GetInfo()
    bits = bmp.GetBitmapBits(True)
    img = Image.frombuffer(
        "RGB", (info["bmWidth"], info["bmHeight"]), bits, "raw", "BGRX", 0, 1
    )
    out = OUT_DIR / filename
    img.save(out, quality=85)
    win32gui.DeleteObject(bmp.GetHandle())
    save_dc.DeleteDC()
    mfc_dc.DeleteDC()
    win32gui.ReleaseDC(hwnd, hwnd_dc)
    return out, ts


def move_and_click(
    x: int, y: int, drag_px: int = 2, hold: float = 0.1, hwnd: int | None = None
) -> None:
    """在物理屏幕坐标处移动并左键点击（同时发送短移以触发游戏悬停检测）。"""
    sw, sh = u.GetSystemMetrics(0), u.GetSystemMetrics(1)

    def abs_move(px: int, py: int) -> None:
        nx = int(px * 65535 / max(1, sw - 1))
        ny = int(py * 65535 / max(1, sh - 1))
        ev = INPUT(type=0, u=INPUTUNION(mi=MOUSEINPUT(dx=nx, dy=ny, dwFlags=0x8001)))
        u.SendInput(1, ctypes.byref(ev), ctypes.sizeof(INPUT))
        if hwnd is not None:
            win32gui.PostMessage(
                hwnd, win32con.WM_MOUSEMOVE, 0, win32api.MAKELONG(int(px), int(py))
            )

    abs_move(x, y)
    time.sleep(0.1)
    if drag_px:
        abs_move(x + drag_px, y)
        time.sleep(0.08)
    dn = INPUT(type=0, u=INPUTUNION(mi=MOUSEINPUT(dwFlags=0x0002)))
    up = INPUT(type=0, u=INPUTUNION(mi=MOUSEINPUT(dwFlags=0x0004)))
    u.SendInput(1, ctypes.byref(dn), ctypes.sizeof(INPUT))
    time.sleep(hold)
    u.SendInput(1, ctypes.byref(up), ctypes.sizeof(INPUT))
    time.sleep(0.18)


def press_key(vk: int, scan: int, hold: float = 0.08) -> None:
    """发送单次按键（带硬件扫描码）。"""
    dn = INPUT(type=1, u=INPUTUNION(ki=KEYBDINPUT(wVk=vk, wScan=scan, dwFlags=0)))
    up = INPUT(type=1, u=INPUTUNION(ki=KEYBDINPUT(wVk=vk, wScan=scan, dwFlags=2)))
    u.SendInput(1, ctypes.byref(dn), ctypes.sizeof(INPUT))
    time.sleep(hold)
    u.SendInput(1, ctypes.byref(up), ctypes.sizeof(INPUT))
    time.sleep(0.15)
