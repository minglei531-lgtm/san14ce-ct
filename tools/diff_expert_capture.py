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

import sys
data=[(n,v,z,fl) for n,v,z,raw,fl in sections if n=='.data' and fl&0x80000000 and not fl&0x20000000]
if not data:raise RuntimeError('No ordinary writable .data section')
print('PID',pid,'base',hex(base),'sections',data,flush=True)
snaps={}
def capture():
 out={}
 for name,va,sz,fl in data:
  for off in range(0,sz,65536):
   length=min(65536,sz-off)
   b=read(base+va+off,length)
   if b and len(b)==length:out[va+off]=b
 return out
for line in sys.stdin:
 args=line.strip().split()
 if not args:continue
 if args[0]=='q':break
 if args[0]=='s':
  snaps[args[1]]=capture()
  print('SNAP',args[1],sum(map(len,snaps[args[1]].values())),flush=True)
 elif args[0]=='find':
  # name:value pairs, where values are decimal integers or floating point
  conditions=[a.split(':') for a in args[1:]]
  results=[]
  for r,buf in snaps[conditions[0][0]].items():
   if any(r not in snaps[n] for n,v in conditions):continue
   arrays=[snaps[n][r] for n,v in conditions]
   for off in range(0,len(buf)-3,4):
    iv=[struct.unpack_from('<I',b,off)[0] for b in arrays]
    fv=[struct.unpack_from('<f',b,off)[0] for b in arrays]
    wanted=[float(v) for n,v in conditions]
    if all(i==v for i,v in zip(iv,wanted)):results.append((hex(r+off),'u32',iv))
    if all(i==v for i,v in zip(fv,wanted)):results.append((hex(r+off),'f32',fv))
  print('MATCHES',len(results),results[:100],flush=True)
k.CloseHandle(h)
