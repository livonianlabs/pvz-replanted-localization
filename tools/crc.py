import sys,struct,zlib,io,re
from UnityPy.helpers import CompressionHelper as C
S,cat=sys.argv[1:3]; c=open(cat,'rb').read(); print('catalog',len(c),c[:16].hex())
def blocks(p):
    b=open(p,'rb').read(); f=io.BytesIO(b)
    def z():
        r=b''
        while (x:=f.read(1))!=b'\0': r+=x
        return r
    sig=z(); ver,=struct.unpack('>I',f.read(4)); z(); rev=z(); size,ci,ui,fl=struct.unpack('>QIII',f.read(20))
    if ver>=7: f.seek((f.tell()+15)&~15)
    if fl&0x80: pos=f.tell(); f.seek(len(b)-ci); bi=f.read(ci); f.seek(pos)
    else: bi=f.read(ci)
    dec=lambda d,u,t: d if t==0 else C.decompress_lzma(d) if t==1 else C.decompress_lz4(d,u)
    bi=dec(bi,ui,fl&63)
    if fl&0x200: f.seek((f.tell()+15)&~15)
    n,=struct.unpack_from('>I',bi,16); o=20; out=b''; ts=set()
    for _ in range(n):
        u,k,t=struct.unpack_from('>IIH',bi,o); o+=10; ts.add(t&63); out+=dec(f.read(k),u,t&63)
    print(p.split('/')[-1],'unityfs',ver,rev,'flags',hex(fl),'compression',ts,'bytes',len(out)); return out
for n in('loc','fonts'):
    crc=zlib.crc32(blocks(f'{S}/bundles/{n}.bundle'))
    print(n,'crc',hex(crc),'at',[m.start() for m in re.finditer(re.escape(struct.pack('<I',crc)),c)])
