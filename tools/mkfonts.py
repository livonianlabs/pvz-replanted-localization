import sys,os,io
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen
from PIL import Image,ImageDraw,ImageFont
S=sys.argv[1]; U=os.environ['LOCALAPPDATA']+'/Microsoft/Windows/Fonts/'
def find(n): return next(p+n for p in('C:/Windows/Fonts/',U) if os.path.exists(p+n))
def sh(f,**k):
    t=TTFont(f'{S}/donors/{f}'); return instancer.instantiateVariableFont(t,{a.axisTag:k.get(a.axisTag,a.defaultValue) for a in t['fvar'].axes})
D={'FNT_MonsterFonts-HouseofTerror':TTFont(find('Oswald-Bold.ttf')),'FNT_Anton-Regular':TTFont(find('Oswald-Bold.ttf')),'FNT_contb':TTFont(find('RussoOne-Regular.ttf')),
'FNT_DwarvenTodcraft':TTFont(find('VollkornSC-Bold.ttf')),'FNT_Knewave-Regular':sh('shantell-i.ttf',wght=800,BNCE=0,INFM=0),'FNT_BrianneTod':sh('shantell.ttf',wght=600,BNCE=0,INFM=0),'pico12':None}
CYR='абвгґдеєжзиіїйклмнопрстуфхцчшщьюяыэъёАБВГҐДЕЄЖЗИІЇЙКЛМНОПРСТУФХЦЧШЩЬЮЯЫЭЪЁ’«»—–…№„“”'
SAME=dict(zip('АВЕКМНОРСТХІЇЁаеорсхуіїё','ABEKMHOPCTXIÏËaeopcxyiïë'))
def h(f,c):
    gs=f.getGlyphSet(); b=BoundsPen(gs); gs[f.getBestCmap()[ord(c)]].draw(b); return b.bounds[3]
res=[]
for n,d in D.items():
    p=f'{S}/ttf/{n}.ttf'; f=TTFont(p); cm=f.getBestCmap(); same=dict(SAME)
    if n=='FNT_DwarvenTodcraft': same.update(zip('вкмнт','bkmht'))
    if n=='pico12': d=TTFont(find('UbuntuMono-Bold.ttf')); 
    sc=h(f,'H')/h(d,'H'); sl=h(f,'x')/h(d,'x')
    if n in('FNT_Knewave-Regular','FNT_BrianneTod'):
        same={}; sl=sum(h(f,c)/h(d,c) for c in 'oaecx')/5; sc=min(sc,sl*1.1)
    print(n,'scale',round(sc,3),round(sl,3)); dg=d.getGlyphSet(); dc=d.getBestCmap(); add={}; miss=''
    order=list(f.getGlyphOrder())
    for c in CYR:
        if ord(c) in cm and not (c in '«»' and 'HouseofTerror' in n): continue
        if c in same and ord(same[c]) in cm: add[ord(c)]=cm[ord(same[c])]; continue
        if ord(c) not in dc: miss+=c; continue
        s=sl if c.islower() else sc; g=dc[ord(c)]
        r=DecomposingRecordingPen(dg); dg[g].draw(r); t=TTGlyphPen(None); r.replay(TransformPen(t,(s,0,0,s,0,0)))
        gl=t.glyph(); gn='cy%04X'%ord(c); order.append(gn); f.setGlyphOrder(order)
        f['glyf'].glyphs[gn]=gl; gl.recalcBounds(f['glyf']); f['glyf'].glyphOrder=order
        f['hmtx'].metrics[gn]=(round(dg[g].width*s),getattr(gl,'xMin',0)); add[ord(c)]=gn
    for t in f['cmap'].tables:
        if t.isUnicode(): t.cmap.update(add)
    for t in('DSIG','hdmx','VDMX','LTSH'):
        if t in f: del f[t]
    o=f'{S}/build/{n}.ttf'; f.save(o); res.append(o)
    left=[c for c in CYR if ord(c) not in TTFont(o).getBestCmap()]; print(n,'added',len(add),'missing',''.join(left) or '-')
im=Image.new('RGB',(1500,120*len(res)),'white'); dr=ImageDraw.Draw(im)
for i,p in enumerate(res):
    ft=ImageFont.truetype(p,42); dr.text((5,120*i),os.path.basename(p),fill='red')
    dr.text((5,120*i+10),'Кошкамыш и Зомби-Футболист! Plants vs Zombies «Мозги»',font=ft,fill='black'); dr.text((5,120*i+60),'Їжак, ґанок, Щедрий Єнот’я ЖЮФЦ эъёй 123',font=ft,fill='black')
im.save(S+'/out/newfonts.png')
