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
print('PID',pid,'base',hex(base),'size',hex(size),flush=True)
# Restrict to module .data, from the mapped PE section header.
head=read(base,4096);nt=struct.unpack_from('<I',head,0x3c)[0];cnt=struct.unpack_from('<H',head,nt+6)[0];opt=struct.unpack_from('<H',head,nt+20)[0]
ranges=[]
for i in range(cnt):
 off=nt+24+opt+40*i;name=head[off:off+8].rstrip(b'\0');vs,va=struct.unpack_from('<II',head,off+8)
 if name==b'.data':ranges.append((va,vs))

import math
def snapshot():
 d={}
 for va,vs in ranges:
  for pos in range(0,vs,4096):
   b=read(base+va+pos,min(4096,vs-pos))
   if b:
    for j,(v,) in enumerate(struct.iter_unpack('<f',b[:len(b)//4*4])):
     if 0.01<=abs(v)<=10000 and math.isfinite(v):d[va+pos+j*4]=v
 return d
initial=snapshot(); prev=initial; cand=dict(initial)
print('float baseline',len(cand),flush=True)
for line in sys.stdin:
 cmd=line.strip()
 if cmd=='q':break
 cur=snapshot()
 if cmd=='change':
  cand={a:v for a,v in cand.items() if a in cur and a in prev and abs(cur[a]-prev[a])>0.0001 and abs(cur[a]-prev[a])<1000}
 elif cmd=='return':
  cand={a:v for a,v in cand.items() if a in cur and abs(cur[a]-initial[a])<max(0.0001,abs(initial[a])*0.0001)}
 elif cmd=='same':
  cand={a:v for a,v in cand.items() if a in cur and a in prev and abs(cur[a]-prev[a])<0.0001}
 else:continue
 prev=cur
 print('remaining',len(cand),'sample',[(hex(a),round(cur[a],5)) for a in list(cand)[:80]],flush=True)
k.CloseHandle(h)
