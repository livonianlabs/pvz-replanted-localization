# mkpatch.py ORIG NEW PATCH : differences between two bundles (or plain files) for pvzpatch.exe
import sys,struct,UnityPy
from UnityPy.helpers import CompressionHelper as C
def dec(p):
    f=open(p,'rb').read()
    if f[:7]!=b'UnityFS': return f,b''
    o=12; o=f.index(b'\0',o)+1; o=f.index(b'\0',o)+1; size,ci,ui,fl=struct.unpack_from('>QIII',f,o); o=(o+20+15)&~15
    if fl&128: bi=f[-ci:] if ci else b''
    else: bi=f[o:o+ci]; o+=ci
    if fl&512: o=(o+15)&~15
    raw=C.decompress_lz4(bi,ui) if fl&63 in(2,3) else bi; n,=struct.unpack_from('>I',raw,16); out=[]
    for i in range(n):
        u,c,g=struct.unpack_from('>IIH',raw,20+10*i); b=f[o:o+c]; o+=c; out.append(b if g&63==0 else C.decompress_lz4(b,u))
    return b''.join(out),bytes(raw[20+10*n:])
A,N,O=sys.argv[1:4]; s,_=dec(A); t,d=dec(N); ops=[]
def lit(a,b):
    if b>a: ops.append((-1,a,b-a))
def cp(f,a,n): ops.append((f,a,n))
def greedy(sa,sb,a,b):   # t[a:b] from s[sa:sb]
    K=16; idx={}
    for i in range(sb-K-((sb-K-sa)%4),sa-1,-4): idx[s[i:i+K]]=i
    i=l=a
    while i+K<=b:
        m=idx.get(t[i:i+K])
        if m is None: i+=1; continue
        n=K
        while i+n<b and m+n<sb and s[m+n]==t[i+n]: n+=1
        while i>l and m>sa and s[m-1]==t[i-1]: i-=1; m-=1; n+=1
        lit(l,i); cp(m,i,n); i+=n; l=i
    lit(l,b)
if not d: 
    assert len(s)==len(t); greedy(0,len(s),0,len(t))
else:
    def objs(p): return {o.path_id:(o.byte_start,o.byte_size,o.type.name) for o in UnityPy.load(p).objects}
    X,Y=objs(A),objs(N); pos=0; spos=0; end=max(x+y for x,y,_ in X.values())
    for i,(b,n,ty) in sorted(Y.items(),key=lambda q:q[1][0]):
        sb,sn,_=X[i]
        if b>pos: greedy(spos if spos<sb else max(0,sb-64),max(sb,64),pos,b) if pos==0 else lit(pos,b)
        if n==sn and s[sb:sb+n]==t[b:b+n]: cp(sb,b,n)
        elif ty=='Texture2D' and n>4*10**6:
            base=s.index(b'\0'*4,sb); r=None
            hs=sn-1024*1024-12; ok=False
            for h in range(sn-1024*1024-64,sn-1024*1024+1):
                k=h+(0)
                if s[sb+h+512*1024:sb+h+512*1024+1024]==t[b+h+512*2048:b+h+512*2048+1024] and s[sb+h+700*1024:sb+h+701*1024]==t[b+h+700*2048:b+h+700*2048+1024] and s[sb+h:sb+h+1024]==t[b+h:b+h+1024]: ok=True; break
            if ok:
                lit(b,b+h)
                for y in range(1024): cp(sb+h+y*1024,b+h+y*2048,1024); lit(b+h+y*2048+1024,b+h+(y+1)*2048)
                lit(b+h+1024*2048,b+n)
            else: print('texture fallback',i); greedy(sb,sb+sn,b,b+n)
        else: greedy(sb,sb+sn,b,b+n)
        pos=b+n; spos=sb+sn
    tail=len(t)-pos; 
    if tail: # unchanged resS after the serialized file
        k=len(s)-len(t)
        import os
        j=len(t)
        q=1
        lo=pos
        # find the longest common suffix quickly
        a0,b0=0,min(len(s),len(t)-pos)
        while a0<b0:
            m=(a0+b0+1)//2
            if s[len(s)-m:]==t[len(t)-m:]: a0=m
            else: b0=m-1
        lit(pos,len(t)-a0); 
        if a0: cp(len(s)-a0,len(t)-a0,a0)
M=[]
for f,a,n in ops:
    if M and f>=0 and M[-1][0]>=0 and M[-1][0]+M[-1][2]==f: M[-1][2]+=n
    elif M and f<0 and M[-1][0]<0: M[-1][2]+=n
    else: M.append([f,a,n])
p=0
for f,a,n in M: assert a==p and (f<0 or s[f:f+n]==t[a:a+n]); p+=n
assert p==len(t)
with open(O,'wb') as w:
    w.write(b'PVZ1'+struct.pack('<ii',len(t),len(d))+d+struct.pack('<i',len(M)))
    for f,a,n in M: w.write(struct.pack('<ii',f,n)+(t[a:a+n] if f<0 else b''))
L=sum(n for f,_,n in M if f<0); z=sum(t[a:a+n].count(0) for f,a,n in M if f<0); print(O.split('/')[-1],'target',len(t),'ops',len(M),'new bytes',L,'of them zero',z)
