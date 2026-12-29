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
base,size=mods[0];h=k.OpenProcess(0x410,False,pid)
if not h:fail()
def read(addr,n):
 buf=C.create_string_buffer(n);got=C.c_size_t()
 if not k.ReadProcessMemory(h,addr,buf,n,C.byref(got)):return None
 return buf.raw[:got.value]


class MBI(C.Structure):
 _fields_=[('BaseAddress',C.c_void_p),('AllocationBase',C.c_void_p),('AllocationProtect',W.DWORD),('PartitionId',W.WORD),('RegionSize',C.c_size_t),('State',W.DWORD),('Protect',W.DWORD),('Type',W.DWORD)]
k.VirtualQueryEx.argtypes=[W.HANDLE,C.c_void_p,C.POINTER(MBI),C.c_size_t]
k.VirtualQueryEx.restype=C.c_size_t
with open('SAN14CE_SC.exe','rb') as f:
 hdr=f.read(64)
 if hdr[:2]!=b'MZ':raise RuntimeError('Invalid DOS header')
 off=struct.unpack_from('<I',hdr,60)[0];f.seek(off)
 nt=f.read(24)
 if nt[:4]!=b'PE\0\0':raise RuntimeError('Invalid PE header')
 count=struct.unpack_from('<H',nt,6)[0];optlen=struct.unpack_from('<H',nt,20)[0]
 f.seek(optlen,1)
 sections=[]
 for i in range(count):
  s=f.read(40);name=s[:8].rstrip(b'\0').decode('ascii','replace')
  vs,va,raw=struct.unpack_from('<III',s,8);flags=struct.unpack_from('<I',s,36)[0]
  sections.append((name,va,vs,raw,flags))
for r in (0x1347c28,0x1347c1c,0x1347c24):
 q=MBI()
 if not k.VirtualQueryEx(h,base+r,C.byref(q),C.sizeof(q)):fail()
 matches=[(n,hex(v),hex(z),hex(raw),hex(fl)) for n,v,z,raw,fl in sections if v<=r and r+4<=v+max(z,raw)]
 print('RVA',hex(r),'base',hex(base),'region',hex(q.BaseAddress or 0),'size',hex(q.RegionSize),'allocation',hex(q.AllocationBase or 0),'state',hex(q.State),'protect',hex(q.Protect),'type',hex(q.Type),'section',matches)
k.CloseHandle(h)
