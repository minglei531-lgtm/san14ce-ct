import pathlib, struct, hashlib
def inspect(name):
 b=pathlib.Path(name).read_bytes()
 u=lambda off:struct.unpack_from('<I',b,off)[0]
 n=u(0x3c); count=struct.unpack_from('<H',b,n+6)[0]; opt=struct.unpack_from('<H',b,n+20)[0]
 sections=[]
 for i in range(count):
  p=n+24+opt+40*i
  label=b[p:p+8].rstrip(b'\0').decode()
  vs,va,rs,raw=struct.unpack_from('<IIII',b,p+8)
  sections.append((label,va,vs,raw,rs))
 print(name,hashlib.sha256(b).hexdigest())
 for label,va,vs,raw,rs in sections:
  print(label,hex(va),hex(vs),hex(raw),hex(rs))
 def sample(r,n):
  for label,va,vs,raw,rs in sections:
   if va<=r<va+vs:
    d=r-va
    return (label,b[raw+d:raw+d+n].hex(' ') if d+n<=rs else 'no file-backed bytes')
  return ('unmapped','')
 for r in ([0xd130,0xd149,0xd156,0x19e68e0,0x123ea2c,0x123ea34,0x123ea38] if 'PK' in name else [0xd130,0xd149,0xd156,0x1347c1c,0x1347c24,0x1347c28]):
  print(hex(r),sample(r,8))
inspect('SAN14PK_SC.exe')
inspect('SAN14CE_SC.exe')
