import ctypes as C, struct, sys
from ctypes import wintypes as W
k=C.WinDLL('kernel32',use_last_error=True)
class PE32(C.Structure):
 _fields_=[('size',W.DWORD),('cnt',W.DWORD),('pid',W.DWORD),('heap',C.c_size_t),('mod',W.DWORD),('threads',W.DWORD),('ppid',W.DWORD),('pri',W.LONG),('flags',W.DWORD),('exe',W.WCHAR*260)]
class MOD(C.Structure):
 _fields_=[('size',W.DWORD),('mid',W.DWORD),('pid',W.DWORD),('g',W.DWORD),('p',W.DWORD),('base',C.POINTER(W.BYTE)),('len',W.DWORD),('h',W.HMODULE),('name',W.WCHAR*256),('path',W.WCHAR*260)]
k.CreateToolhelp32Snapshot.argtypes=[W.DWORD,W.DWORD];k.CreateToolhelp32Snapshot.restype=W.HANDLE
k.Process32FirstW.argtypes=k.Process32NextW.argtypes=[W.HANDLE,C.POINTER(PE32)]
k.Module32FirstW.argtypes=k.Module32NextW.argtypes=[W.HANDLE,C.POINTER(MOD)]
k.CloseHandle.argtypes=[W.HANDLE]
k.OpenProcess.argtypes=[W.DWORD,W.BOOL,W.DWORD];k.OpenProcess.restype=W.HANDLE
k.ReadProcessMemory.argtypes=[W.HANDLE,C.c_void_p,C.c_void_p,C.c_size_t,C.POINTER(C.c_size_t)]
def fail(): raise C.WinError(C.get_last_error())
s=k.CreateToolhelp32Snapshot(2,0);p=PE32();p.size=C.sizeof(p); found=[]
ok=k.Process32FirstW(s,C.byref(p))
while ok:
 if p.exe.lower()=='san14ce_sc.exe':found.append(p.pid)
 ok=k.Process32NextW(s,C.byref(p))
k.CloseHandle(s)
if len(found)!=1: raise RuntimeError(f'Expected one game, got {len(found)}')
pid=found[0];s=k.CreateToolhelp32Snapshot(0x18,pid);m=MOD();m.size=C.sizeof(m);ok=k.Module32FirstW(s,C.byref(m)); mods=[]
while ok:
 if m.name.lower()=='san14ce_sc.exe':mods.append((C.cast(m.base,C.c_void_p).value,m.len))
 ok=k.Module32NextW(s,C.byref(m))
k.CloseHandle(s)
if len(mods)!=1:raise RuntimeError('Module not unique')
base,size=mods[0];h=k.OpenProcess(0x438,False,pid)
if not h:fail()
def read(addr,n):
 buf=C.create_string_buffer(n);got=C.c_size_t()
 if not k.ReadProcessMemory(h,addr,buf,n,C.byref(got)):return None
 return buf.raw[:got.value]

import time
k.WriteProcessMemory.argtypes=[W.HANDLE,C.c_void_p,C.c_void_p,C.c_size_t,C.POINTER(C.c_size_t)]
def write(addr,data):
 n=C.c_size_t()
 if not k.WriteProcessMemory(h,addr,data,len(data),C.byref(n)) or n.value!=len(data):fail()


class MBI(C.Structure):
 _fields_=[('BaseAddress',C.c_void_p),('AllocationBase',C.c_void_p),('AllocationProtect',W.DWORD),('PartitionId',W.WORD),('RegionSize',C.c_size_t),('State',W.DWORD),('Protect',W.DWORD),('Type',W.DWORD)]
k.VirtualQueryEx.argtypes=[W.HANDLE,C.c_void_p,C.POINTER(MBI),C.c_size_t]
k.VirtualQueryEx.restype=C.c_size_t

import time, datetime, json
if pid!=31236 or base!=0x7ff6004f0000:raise RuntimeError('Unexpected game')


import pathlib
rows=[]
for label,a in [('A',base+0x1a4c02c),('B',base+0x1a4c71c),('private',0x19551e1331c)]:
 m=MBI()
 if not k.VirtualQueryEx(h,a,C.byref(m),C.sizeof(m)):fail()
 row=dict(label=label,address=hex(a),allocation=hex(m.AllocationBase or 0),region=hex(m.BaseAddress or 0),size=hex(m.RegionSize),state=hex(m.State),protect=hex(m.Protect),type=hex(m.Type))
 if m.State==0x1000 and m.Protect in (2,4) and a+4<=(m.BaseAddress or 0)+m.RegionSize:
  b=read(a,4);row['value']=int.from_bytes(b,'little') if b and len(b)==4 else None
 rows.append(row)
out=dict(time=datetime.datetime.now().astimezone().isoformat(),pid=pid,base=hex(base),rows=rows)
pathlib.Path('SAN14_camera_work/trade_page_followup.json').write_text(json.dumps(out,indent=2),encoding='utf-8')
print(json.dumps(out),flush=True)
k.CloseHandle(h)
