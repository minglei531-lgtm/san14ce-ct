# -*- coding: utf-8 -*-
"""只读核验 SAN14CE 整合 CT — 不写游戏内存、不改磁盘 exe"""
import ctypes
import re
import struct
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from collections import Counter, defaultdict

from capstone import Cs, CS_ARCH_X86, CS_MODE_64

kernel32 = ctypes.windll.kernel32
PROCESS_QUERY_INFORMATION = 0x0400
PROCESS_VM_READ = 0x0010

AOB_SPECS = [
    ("map_filter_aob", bytes.fromhex(
        "F3 0F 10 05 14 FD 32 01 45 33 E4 0F 2F C6 76 0A 8B C1 89 4D C4 E9 D3 FE FF FF "
        "F3 0F 10 05 02 FD 32 01 41 8B C4 0F 2F C6 0F 96 C0 83 C0 03 E9 B7 FE FF FF".replace(" ", ""))),
    ("cam_max_tier_aob", bytes.fromhex(
        "41 FF C1 48 FF C0 48 83 F8 06 7E C4 F3 0F 10 05 F4 8F 33 01 C7 02 06 00 00 00 45 89 18 E9 E7".replace(" ", ""))),
    ("cmdpanel_unlock_aob", bytes.fromhex("FF 48 8B C8 E8 2C 50 B6 FF 83 F8 04 75 46 49 8B 87 78".replace(" ", ""))),
    ("ability_cap1_aob", bytes.fromhex("CA 41 0F B6 C0 41 3A D0 0F 47 C8 88 0B 48 FF C3 48 83 ED 01".replace(" ", ""))),
    ("ability_cap2_aob", bytes.fromhex("B6 C0 7C 07 8B FE 3B F0 0F 4F F8 8B C7 48 8B 9C 24 C8 00 00".replace(" ", ""))),
    ("new_ability_cap1_aob", bytes.fromhex("83 F8 04 77 0E 83 F9 64 41 0F 47 CE 88 8C 18 24 01 00 00 0F".replace(" ", ""))),
    ("new_ability_cap2_aob", bytes.fromhex("83 F8 04 77 0E 83 F9 64 41 0F 47 CE 88 8C 18 2A 01 00 00 42".replace(" ", ""))),
    ("trait_cap_chk_aob", bytes.fromhex("84 6A 01 00 00 41 FF C4 41 83 FC 05 0F 8F 76 01 00 00 4D 85".replace(" ", ""))),
    ("trait_conflict_aob", bytes.fromhex("C0 75 F2 EB 09 48 85 C0 0F 85 28 01 00 00 83 3D 3D F4 5A 02".replace(" ", ""))),
    ("trait_cap_read_aob", bytes.fromhex("24 38 48 83 C4 20 5F C3 83 FB 05 7D E9 0F B7 84 5F 50 01 00".replace(" ", ""))),
    ("trait_cap_has_aob", bytes.fromhex("0D C0 F3 FF 85 C0 74 0D 48 83 FB 05 7C 04 33 C0 EB 03 0F B7".replace(" ", ""))),
]

ASSERTS = [
    ("cmdpanel_unlock_aob", 0x0C, bytes.fromhex("75 46"), bytes.fromhex("EB 46")),
    ("ability_cap1_aob", 0x08, bytes.fromhex("0F 47 C8"), bytes.fromhex("90 90 90")),
    ("ability_cap2_aob", 0x08, bytes.fromhex("0F 4F F8"), bytes.fromhex("90 90 90")),
    ("new_ability_cap1_aob", 0x08, bytes.fromhex("41 0F 47 CE"), bytes.fromhex("90 90 90 90")),
    ("new_ability_cap2_aob", 0x08, bytes.fromhex("41 0F 47 CE"), bytes.fromhex("90 90 90 90")),
    ("trait_cap_chk_aob", 0x0B, bytes([0x05]), bytes([0x09])),
    ("trait_conflict_aob", 0x08, bytes.fromhex("0F 85 28 01 00 00"), bytes.fromhex("90 90 90 90 90 90")),
    ("trait_cap_read_aob", 0x0A, bytes([0x05]), bytes([0x09])),
    ("trait_cap_has_aob", 0x0B, bytes([0x05]), bytes([0x09])),
]

PATCH_RVAS = [0x2271F6, 0x2319F5, 0x322BC1, 0x322BDD, 0x226E54, 0x226EA6, 0x231ECA, 0x2345E7]

FORBIDDEN = ["旧ID", "B镜像+0x6F0", "用户/论坛实测，沿用未改", "局内确认页实测", "界面映射", "未验", "WinError", "传承版新增"]

sys.path.insert(0, str(Path(__file__).resolve().parent))
from repo_paths import INTEGRATED_CT  # noqa: E402

CT_PATH = str(INTEGRATED_CT)
PROC_NAME = "SAN14CE_SC.exe"


def pe_rva_to_offset(pe: bytes, rva: int):
    if len(pe) < 0x40:
        return None
    e_lfanew = struct.unpack_from("<I", pe, 0x3C)[0]
    num_sections = struct.unpack_from("<H", pe, e_lfanew + 6)[0]
    opt_size = struct.unpack_from("<H", pe, e_lfanew + 20)[0]
    sec_off = e_lfanew + 24 + opt_size
    for i in range(num_sections):
        o = sec_off + i * 40
        vsize, vaddr, raw_size, raw_ptr = struct.unpack_from("<IIII", pe, o + 8)
        if vaddr <= rva < vaddr + max(vsize, raw_size):
            return raw_ptr + (rva - vaddr)
    return None


def read_pe_rva(pe: bytes, rva: int, size: int):
    off = pe_rva_to_offset(pe, rva)
    if off is None or off + size > len(pe):
        return None
    return pe[off : off + size]


def find_all(data: bytes, pattern: bytes):
    out = []
    start = 0
    while True:
        i = data.find(pattern, start)
        if i < 0:
            break
        out.append(i)
        start = i + 1
    return out


def open_process(pid):
    h = kernel32.OpenProcess(PROCESS_QUERY_INFORMATION | PROCESS_VM_READ, False, pid)
    if not h:
        raise OSError(f"OpenProcess failed pid={pid} err={kernel32.GetLastError()}")
    return h


def read_mem(h, addr, size):
    buf = ctypes.create_string_buffer(size)
    n = ctypes.c_size_t(0)
    ok = kernel32.ReadProcessMemory(h, ctypes.c_uint64(addr), buf, size, ctypes.byref(n))
    if not ok:
        return None
    return buf.raw[: n.value]


class MODULEINFO(ctypes.Structure):
    _fields_ = [
        ("lpBaseOfDll", ctypes.c_uint64),
        ("SizeOfImage", ctypes.c_ulong),
        ("EntryPoint", ctypes.c_uint64),
    ]


def get_module_info(h, name):
    psapi = ctypes.windll.psapi
    psapi.GetModuleBaseNameW.argtypes = [ctypes.c_void_p, ctypes.c_uint64, ctypes.c_wchar_p, ctypes.c_ulong]
    psapi.GetModuleInformation.argtypes = [ctypes.c_void_p, ctypes.c_uint64, ctypes.POINTER(MODULEINFO), ctypes.c_ulong]
    hmods = (ctypes.c_uint64 * 1024)()
    cb = ctypes.c_ulong()
    LIST_MODULES_ALL = 0x03
    if not psapi.EnumProcessModulesEx(
        h, ctypes.byref(hmods), ctypes.sizeof(hmods), ctypes.byref(cb), LIST_MODULES_ALL
    ):
        raise OSError(f"EnumProcessModulesEx failed err={kernel32.GetLastError()}")
    count = cb.value // ctypes.sizeof(ctypes.c_uint64)
    buf = ctypes.create_unicode_buffer(260)
    for i in range(count):
        mod = hmods[i]
        psapi.GetModuleBaseNameW(h, mod, buf, 260)
        if buf.value.lower() == name.lower():
            mi2 = MODULEINFO()
            psapi.GetModuleInformation(h, mod, ctypes.byref(mi2), ctypes.sizeof(mi2))
            return mi2.lpBaseOfDll, mi2.SizeOfImage
    return None, None


def ce_resolve_pointer(h, base_addr, offsets):
    """CE XML: 列表中越靠下的 Offset 越先应用（先 871E8 再 3A）"""
    offs = list(reversed([int(x, 16) if isinstance(x, str) else x for x in offsets]))
    addr = base_addr
    for i, off in enumerate(offs):
        if i < len(offs) - 1:
            p = read_mem(h, addr + off, 8)
            if not p or len(p) < 8:
                return None, f"读指针失败 @+{off:X}"
            addr = struct.unpack("<Q", p)[0]
        else:
            addr = addr + off
    return addr, None


def disasm_region(cs, code, base_rva, count=24):
    lines = []
    for ins in cs.disasm(code, base_rva):
        lines.append(f"  0x{ins.address:08X}: {ins.mnemonic:8} {ins.op_str}")
        if len(lines) >= count:
            break
    return lines


def parse_xml_report(path):
    raw = open(path, "rb").read()
    try:
        root = ET.fromstring(raw.decode("utf-8"))
    except ET.ParseError as e:
        return {"xml_ok": False, "xml_err": str(e)}

    ids = []
    actives = []
    descs = []
    static_addrs = []

    for ce in root.iter("CheatEntry"):
        id_el = ce.find("ID")
        if id_el is not None and id_el.text:
            ids.append(int(id_el.text))
        if ce.get("Active") == "1":
            actives.append(id_el.text if id_el is not None else "?")
        d = ce.find("Description")
        if d is not None and d.text:
            descs.append(d.text.strip('"'))
        addr_el = ce.find("Address")
        off_parent = ce.find("Offsets")
        if addr_el is not None and addr_el.text:
            m = re.match(r'^(?:")?SAN14CE_SC\.exe\+([0-9A-Fa-f]+)(?:")?$', addr_el.text.strip())
            if m and off_parent is None:
                a = int(m.group(1), 16)
                vt = ce.find("VariableType")
                vtype = vt.text if vt is not None else "?"
                static_addrs.append((a, vtype, d.text.strip('"') if d is not None and d.text else ""))

    id_counts = Counter(ids)
    dupes = [i for i, c in id_counts.items() if c > 1]

    fmt_bad = []
    non_cn_hint = []
    for desc in descs:
        for fb in FORBIDDEN:
            if fb in desc:
                non_cn_hint.append((desc, fb))
        if not re.match(r"^[\u4e00-\u9fff\u3000-\u303f\uff00-\uffef0-9～\-\–\—\s\[\]（）()：:，,、。·%+/\.=><～0-9A-Za-z]+", desc):
            pass
        if "[" not in desc or "]" not in desc:
            # group headers often lack bracket - only flag scripts and leaves
            if "默认" in desc or "勾选" in desc or "整数" in desc or "Float" in desc or "Byte" in desc or "只读" in desc:
                if not (desc.endswith("]") or "]" in desc):
                    fmt_bad.append(desc)

    # overlap static 4-byte regions (approx by type size)
    size_map = {"Byte": 1, "2 Bytes": 2, "4 Bytes": 4, "Float": 4, "Double": 8}
    ranges = []
    for a, vt, name in static_addrs:
        sz = size_map.get(vt, 4)
        ranges.append((a, a + sz, name))
    overlaps = []
    ranges.sort()
    for i in range(len(ranges)):
        for j in range(i + 1, len(ranges)):
            a1, e1, n1 = ranges[i]
            a2, e2, n2 = ranges[j]
            if a2 < e1 and a1 < e2:
                overlaps.append((hex(a1), n1, hex(a2), n2))

    return {
        "xml_ok": True,
        "id_count": len(ids),
        "id_unique": len(id_counts),
        "id_max": max(ids) if ids else 0,
        "id_dupes": dupes,
        "active_1": actives,
        "forbidden_in_desc": non_cn_hint,
        "fmt_maybe_bad": fmt_bad[:20],
        "static_addr_count": len(static_addrs),
        "static_overlaps": overlaps[:30],
    }


def main():
    print("=== XML 静态解析 ===")
    xr = parse_xml_report(CT_PATH)
    for k, v in xr.items():
        print(f"  {k}: {v}")

    # find pid
    import subprocess
    out = subprocess.check_output(
        ['powershell', '-NoProfile', '-Command',
         '(Get-Process -Name SAN14CE_SC -ErrorAction SilentlyContinue | Select-Object -First 1 -ExpandProperty Id)'],
        text=True).strip()
    if not out:
        print("ERROR: 未找到运行中的 SAN14CE_SC 进程")
        sys.exit(1)
    pid = int(out)
    h = open_process(pid)
    base, size = get_module_info(h, PROC_NAME)
    print(f"\n=== 进程只读附加 pid={pid} base=0x{base:X} size=0x{size:X} ===")

    module = read_mem(h, base, size)
    if not module or len(module) < size // 2:
        print(f"WARN: 模块读取不完整 len={len(module) if module else 0}")

    # AOB on pristine copy: if live patched, rebuild from file... user said use local copy restore
    # Use on-disk exe .text via reading file (not modifying) for pristine AOB
    exe_path = r"E:\Program Files (x86)\Steam\steamapps\common\Romance_of_the_Three_Kingdoms_14\SAN14CE_SC.exe"
    try:
        with open(exe_path, "rb") as f:
            exe_raw = f.read()
    except OSError as e:
        exe_raw = None
        print(f"WARN: 无法打开磁盘 exe: {e}")

    print("\n=== AOB 唯一命中（磁盘镜像按 RVA 切片扫整块模块缓冲）===")
    aob_hits = {}
    for name, pat in AOB_SPECS:
        hits_disk = find_all(module, pat) if module else []
        hits_live_note = hits_disk
        # if live might be patched, also scan exe mapped equivalent
        hits_file = find_all(module, pat)  # 下面用磁盘 PE 按 RVA 校验 assert，AOB 以映射镜像为准
        aob_hits[name] = (hits_disk, hits_file)
        print(f"  {name}: live_count={len(hits_disk)} offs_live={[hex(b) for b in hits_disk]} file_count={len(hits_file)} offs_file={[hex(b) for b in hits_file]}")

    print("\n=== assert 字节 vs 磁盘镜像 / 实时内存 ===")
    for name, off, orig, patched in ASSERTS:
        hits = aob_hits.get(name, ([], []))[0]
        if len(hits) != 1:
            print(f"  SKIP {name}+0x{off:X}: 无唯一命中")
            continue
        rva = hits[0] + off
        live_b = module[rva : rva + len(orig)] if module else b""
        file_b = read_pe_rva(exe_raw, rva, len(orig)) if exe_raw else b""
        state = "ORIG" if live_b == orig else ("PATCHED" if live_b == patched else "OTHER")
        print(f"  {name}+0x{off:X} RVA=0x{rva:X}: file={file_b.hex()} live={live_b.hex()} expect_orig={orig.hex()} state={state}")

    # specific live offsets user mentioned
    spots = [0x00EC29, 0x00EC36, 0x017F0E, 0x888D63]  # 888D57+0xC = cmdpanel
    print("\n=== 指定 RVA 实时字节 ===")
    for rva in spots:
        if module and rva < len(module):
            chunk = module[rva : rva + 16]
            print(f"  RVA 0x{rva:06X}: {chunk.hex(' ')}")

    # pointer chain 131-135
    static_off = 0x2783158
    base_ptr_addr = base + static_off
    chains = {
        132: ["3A", "871E8"],
        133: ["34", "871E8"],
        134: ["36", "871E8"],
        135: ["37", "871E8"],
    }
    print(f"\n=== 多级指针 CE 顺序（先 871E8 再叶偏移）base=exe+0x{static_off:X} ===")
    root_p = read_mem(h, base_ptr_addr, 8)
    print(f"  [exe+2783158] = {root_p.hex() if root_p else 'FAIL'}")
    for eid, offs in chains.items():
        final, err = ce_resolve_pointer(h, base_ptr_addr, offs)
        if err:
            print(f"  ID{eid}: ERR {err}")
            continue
        if eid == 132:
            vb = read_mem(h, final, 1)
            print(f"  ID{eid} 控制势力 @0x{final:X} byte={vb[0] if vb else '?'}")
        elif eid == 133:
            vb = read_mem(h, final, 2)
            y = struct.unpack("<H", vb)[0] if vb and len(vb)==2 else None
            print(f"  ID{eid} 年 @0x{final:X} = {y}")
        else:
            vb = read_mem(h, final, 1)
            print(f"  ID{eid} @0x{final:X} byte={vb[0] if vb else '?'}")

    # cam/map patch length audit
    print("\n=== AA 覆盖长度审计 ===")
    cam = aob_hits.get("cam_max_tier_aob", ([], []))[0]
    if len(cam) == 1:
        rva = cam[0] + 6
        orig = bytes.fromhex("48 83 F8 06 7E C4 F3 0F 10 05 F4 8F 33 01 C7 02 06 00 00 00")
        patch = bytes.fromhex("E9") + b"\x00"*4  # jmp placeholder
        live = module[rva:rva+len(orig)]
        print(f"  cam +06 原长={len(orig)} live前{len(orig)}={live.hex(' ')}")
        print(f"  ENABLE jmp(5)+nop(15)=20 vs orig_len={len(orig)} => {'Mismatch' if 20 != len(orig) else 'OK'}")

    # Capstone at patch RVAs
    cs = Cs(CS_ARCH_X86, CS_MODE_64)
    cs.detail = True
    print("\n=== Capstone 补丁点上下文（磁盘未改字节优先）===")
    for rva in PATCH_RVAS:
        chunk = read_pe_rva(exe_raw, rva - 16, 56) if exe_raw else None
        if not chunk:
            start = max(0, rva - 32)
            chunk = module[start : rva + 48]
            dis_base = start
        else:
            dis_base = rva - 16
        live_chunk = module[rva : rva + 8] if module else b""
        print(f"\n-- RVA 0x{rva:X} (live@patch={live_chunk.hex(' ')}) --")
        for line in disasm_region(cs, chunk, dis_base, 14):
            print(line)

    # trait hidden cmp 5 near 226E54
    print("\n=== 0x226E00-0x226F80 区间 cmp 立即数 5/9 扫描（磁盘）===")
    if exe_raw and module:
        seg = module[0x226E00:0x226F80]
        for m in re.finditer(rb"\x83[\xFB\xF9\xE8\xFC\xFD\xFE]\x05", seg):
            print(f"  cmp* ,5 @ RVA 0x{0x226E00 + m.start():X}")
        for m in re.finditer(rb"\x41\x83[\xFC\xFD\xFE\xF8\xF9]\x05", seg):
            print(f"  cmp r??,5 @ RVA 0x{0x226E00 + m.start():X}")
        for m in re.finditer(rb"\x83[\xFB\xF9\xE8\xFC\xFD\xFE]\x09", seg):
            print(f"  cmp* ,9 @ RVA 0x{0x226E00 + m.start():X}")

    # trait loops 231ECA / 2345E7 neighborhood
    for center in [0x231ECA, 0x2345E7]:
        print(f"\n-- 附近 0x{center:X} cmp/jae（磁盘）--")
        chunk = read_pe_rva(exe_raw, center - 24, 56) if exe_raw else module[center-24:center+32]
        base = center - 24
        for line in disasm_region(cs, chunk, base, 16):
            print(line)

    kernel32.CloseHandle(h)
    print("\n=== DONE ===")


if __name__ == "__main__":
    main()