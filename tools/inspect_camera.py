import struct, pathlib, capstone
class PE:
 def __init__(self,p):
  self.b=pathlib.Path(p).read_bytes()
  u=lambda o:struct.unpack_from('<I',self.b,o)[0]
  n=u(0x3c); count=struct.unpack_from('<H',self.b,n+6)[0]; opt=struct.unpack_from('<H',self.b,n+20)[0]; self.s=[]
  for i in range(count):
   t=n+24+opt+40*i
   name=self.b[t:t+8].rstrip(b'\0').decode(); vs,va,sz,raw=struct.unpack_from('<IIII',self.b,t+8)
   self.s.append((name,va,vs,raw,sz))
 def off(self,r):
  for name,va,vs,raw,sz in self.s:
   if va<=r<va+sz:return raw+r-va
  raise ValueError(hex(r))
 def data(self,r,n):
  o=self.off(r);return self.b[o:o+n]
 def dis(self,r,n):
  md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_64)
  for i in md.disasm(self.data(r,n),r):print(f'{i.address:08X} {i.bytes.hex(" "):25} {i.mnemonic:8} {i.op_str}')
p=PE('SAN14PK_SC.exe'); q=PE('SAN14CE_SC.exe')
print(p.s); print(q.s)
print('OLD code');p.dis(0xd130,64)
for r in [0x123ea2c,0x123ea34,0x123ea38,0x19e68e0]:
 print(hex(r),p.data(r,12).hex())
for r in [0x1347c1c,0x1347c24,0x1347c28]:
 print(hex(r),q.data(r,4).hex(),struct.unpack('<f',q.data(r,4))[0])
