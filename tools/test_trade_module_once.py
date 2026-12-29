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

r=int(sys.argv[1],16)
if r not in (0x1a4c02c,0x1a4c71c):raise RuntimeError('Unexpected target')
addr=base+r
m=MBI()
if not k.VirtualQueryEx(h,addr,C.byref(m),C.sizeof(m)):fail()
print('PAGE',hex(m.State),hex(m.Protect),hex(m.Type),flush=True)
if (m.State,m.Protect,m.Type)!=(0x1000,4,0x1000000) or addr+4>m.BaseAddress+m.RegionSize:raise RuntimeError('Unexpected page')
def val(a):
 b=read(a,4)
 if not b or len(b)!=4:raise RuntimeError('Read failed')
 return int.from_bytes(b,'little')
pair=[base+0x1a4c02c,base+0x1a4c71c]
if [val(a) for a in pair]!=[114,114]:raise RuntimeError('Unexpected baseline')
old=read(addr,4);new=(100).to_bytes(4,'little')
with open(f'SAN14_camera_work/trade_module_{r:x}_test.jsonl','x',encoding='utf-8') as f:
 def log(stage):
  row=dict(time=datetime.datetime.now().astimezone().isoformat(),stage=stage,values=[val(a) for a in pair])
  f.write(json.dumps(row)+'\n');f.flush()
 try:
  write(addr,new)
  print('ACTIVE',val(addr),datetime.datetime.now().astimezone().isoformat(),flush=True)
  deadline=time.monotonic()+45
  expected=[100,114] if r==0x1a4c02c else [114,100]
  while time.monotonic()<deadline:
   log('active')
   if [val(a) for a in pair]!=expected:raise RuntimeError('Unexpected value')
   time.sleep(.5)
 finally:
  cur=read(addr,4)
  if cur==new:write(addr,old)
  elif cur!=old:raise RuntimeError('Unexpected restoration value')
  log('restored')
  print('RESTORED',val(addr),datetime.datetime.now().astimezone().isoformat(),flush=True)
  k.CloseHandle(h)
