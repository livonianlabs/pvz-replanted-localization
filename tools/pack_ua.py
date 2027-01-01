import sys,json,struct,hashlib,os,re,lz4.block
import numpy as np
from PIL import Image
import UnityPy
from UnityPy.export import Texture2DConverter as TC
S=sys.argv[1]; K=json.load(open(S+'/out/blk.json')); T=json.load(open(S+'/out/tex.json')); B=K['B']; src=S+'/bundles/sprites.bundle'; U=131072
R0=K['D'][1][0]; edits=[]
for n,t in T.items():
    im=Image.open(f'{S}/artUA/{n}.png').convert('RGBA'); assert im.size==(t['w'],t['h']),n
    if t['fmt']==4:
        d=b''; w,h=im.size
        for m in range(t['mips']):
            q=im if m==0 else im.resize((max(1,w>>m),max(1,h>>m)),Image.BOX if m==1 else Image.LANCZOS); d+=q.transpose(Image.FLIP_TOP_BOTTOM).tobytes()
    else: d=bytes(TC.image_to_texture2d(im,t['fmt'],flip=True)[0])
    assert len(d)==t['size'],(n,len(d),t['size']); edits.append((R0+t['offset'],d))
env=UnityPy.load(src)
for o in env.objects:       # sprite outline -> full rectangle, same byte size
    if o.type.name!='Sprite': continue
    n=o.peek_name()
    if n not in T or 'ZenGarden' in n: continue
    raw=o.get_raw_data(); t=o.read_typetree(); rd=t['m_RD']; vd=rd['m_VertexData']; ch=vd['m_Channels']; N=vd['m_VertexCount']; data=bytearray(vd['m_DataSize'])
    act=[(i,c) for i,c in enumerate(ch) if c['dimension']&15]; assert all(c['format']==0 for _,c in act),act
    strides={}
    for i,c in act: strides[c['stream']]=max(strides.get(c['stream'],0),c['offset']+4*(c['dimension']&15))
    base={};p=0
    for s in sorted(strides): base[s]=p; p=(p+strides[s]*N+15)&~15
    def view(c): return np.ndarray((N,c['dimension']&15),'<f4',data,base[c['stream']]+c['offset'],(strides[c['stream']],4))
    V={i:view(c) for i,c in act}; pos=V[0]; r=t['m_Rect']; ppu=t['m_PixelsToUnits']; pv=t['m_Pivot']
    x0,y0=-pv['x']*r['width']/ppu,-pv['y']*r['height']/ppu; x1,y1=x0+r['width']/ppu,y0+r['height']/ppu; e=.02
    assert pos[:,0].min()>=x0-e and pos[:,0].max()<=x1+e and pos[:,1].min()>=y0-e and pos[:,1].max()<=y1+e,(n,pos.min(0),pos.max(0),x0,y0,x1,y1)
    for i,v in V.items():
        if i==0: continue
        assert v.shape[1]==2; print(n,'uv channel',i,v.min(0),v.max(0))
    q=[(x0,y0,0,0),(x0,y1,0,1),(x1,y1,1,1),(x1,y0,1,0)]
    for j in range(N):
        a=q[j if j<4 else 0]; pos[j,:2]=a[:2]
        for i,v in V.items():
            if i: v[j]=a[2:]
    vd['m_DataSize']=bytes(data); ib=rd['m_IndexBuffer']; L=len(ib); nb=struct.pack('<6H',0,1,2,0,2,3)+bytes(L-12); rd['m_IndexBuffer']=type(ib)(nb) if isinstance(ib,(bytes,bytearray)) else list(nb)
    assert len(rd['m_SubMeshes'])==1
    for sm in rd['m_SubMeshes']:
        if 'localAABB' in sm: sm['localAABB']={'m_Center':dict(x=(x0+x1)/2,y=(y0+y1)/2,z=0.0),'m_Extent':dict(x=(x1-x0)/2,y=(y1-y0)/2,z=0.0)}
    o.save_typetree(t); new=bytes(o.data); assert len(new)==len(raw),(n,len(new),len(raw)); edits.append((K['D'][0][0]+o.byte_start,new,bytes(raw)))
print('edits',len(edits))
f=open(src,'rb'); cu=[0]; 
for b in B: cu.append(cu[-1]+b[1])
ds=K['ds']; blocks={}
def blk(i):
    if i not in blocks:
        f.seek(ds+cu[i]); blocks[i]=bytearray(lz4.block.decompress(f.read(B[i][1]),uncompressed_size=B[i][0]))
    return blocks[i]
for e in edits:
    off,d=e[:2]; p=0
    while p<len(d):
        i,o=divmod(off+p,U); b=blk(i); k=min(len(d)-p,len(b)-o)
        if len(e)==3: assert bytes(b[o:o+k])==e[2][p:p+k],'serialized offset mismatch'
        b[o:o+k]=d[p:p+k]; p+=k
NB=[list(b) for b in B]; nc={}
for i,b in blocks.items():
    c=lz4.block.compress(bytes(b),mode='high_compression',compression=9,store_size=False); fl=B[i][2]
    if len(c)>=len(b): c=bytes(b); fl&=~63
    nc[i]=c; NB[i]=[len(b),len(c),fl]
f.seek(K['ip']); info=lz4.block.decompress(f.read(K['ci']),uncompressed_size=K['ui'])
ni=info[:20]+b''.join(struct.pack('>IIH',*b) for b in NB)+info[20+10*len(B):]; assert len(ni)==len(info)
nci=lz4.block.compress(ni,mode='high_compression',compression=9,store_size=False)
f.seek(0); head=f.read(K['hp']); nds=(K['ip']+len(nci)+15)&~15; tot=nds+sum(b[1] for b in NB)
H=head+struct.pack('>QIII',tot,len(nci),K['ui'],K['fl']); H+=bytes(K['ip']-len(H))+nci; H+=bytes(nds-len(H))
fwd=[];rev=[];patch=bytearray(H);save=[(0,ds)]; fwd.append(('P',0,len(H))); rev.append(('P',0,ds)); sv=ds; no=nds; i=0; n=len(B)
while i<n:
    j=i; ch=i in nc
    while j<n and (j in nc)==ch: j+=1
    ol=cu[j]-cu[i]
    if ch:
        d=b''.join(nc[k] for k in range(i,j)); fwd.append(('P',len(patch),len(d))); patch+=d; rev.append(('P',sv,ol)); save.append((ds+cu[i],ol)); sv+=ol; no+=len(d)
    else: fwd.append(('C',ds+cu[i],ol)); rev.append(('C',no,ol)); no+=ol
    i=j
assert no==tot
open(S+'/buildUA/sprites.patch','wb').write(patch)
def apply(ops,a,b,out):
    h=hashlib.sha1()
    with open(a,'rb') as A,open(b,'rb') as P,open(out,'wb') as O:
        for k,o,l in ops:
            s=A if k=='C' else P; s.seek(o)
            while l: d=s.read(min(l,1<<24)); assert d; O.write(d); h.update(d); l-=len(d)
    return h.hexdigest()
with open(S+'/buildUA/sprites.saved','wb') as o:
    for a,l in save: f.seek(a); o.write(f.read(l))
hn=apply(fwd,src,S+'/buildUA/sprites.patch',S+'/buildUA/sprites.new'); ho=apply(rev,S+'/buildUA/sprites.new',S+'/buildUA/sprites.saved',S+'/buildUA/sprites.back')
h0=hashlib.sha1(); f.seek(0)
while d:=f.read(1<<24): h0.update(d)
assert ho==h0.hexdigest(); os.remove(S+'/buildUA/sprites.back')
W=lambda p,x:open(S+'/buildUA/'+p,'w',newline='\r\n').write('\n'.join(f'{k} {o} {l}' for k,o,l in x)+'\n')
W('sprites.fwd',fwd); W('sprites.rev',rev); W('sprites.sav',[('C',a,l) for a,l in save]); json.dump(dict(old=ho,new=hn,name=os.path.basename(K['path'])),open(S+'/buildUA/sprites.json','w'))
print('REVERSE EXACT; patch MB',len(patch)/1e6,'saved MB',sv/1e6,'ops',len(fwd),'old/new',ho[:12],hn[:12])
