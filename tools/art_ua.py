import sys,glob,random,re
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
S=sys.argv[1]; L=S+'/tex/loc/'; O=S+'/artUA/'
def inst(name,**k):
    t=TTFont(S+'/donors/shantell.ttf'); i=instancer.instantiateVariableFont(t,{a.axisTag:k.get(a.axisTag,a.defaultValue) for a in t['fvar'].axes}); p=O+name+'.ttf'; i.save(p); return p
HAND=inst('hand',wght=560,BNCE=30,INFM=100); HEAVY=inst('heavy',wght=800,BNCE=25,INFM=60)
def arr(p): return np.asarray(Image.open(p).convert('RGBA')).astype(np.float32)
def dil(m,r): return np.asarray(Image.fromarray((m*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(2*r+1)))>127
def plate(files,isText,r):
    base=arr(files[0]); H,W=base.shape[:2]; A=[]
    for f in files:
        a=arr(f)
        if a.shape!=base.shape: a=np.asarray(Image.fromarray(a.astype(np.uint8)).crop((0,0,W,H))).astype(np.float32)
        A.append(a)
    A=np.stack(A); M=np.stack([dil(isText(a),r) for a in A]); anyT=M.any(0)
    B=np.where(M[...,None],np.nan,A)
    import warnings; warnings.simplefilter('ignore'); med=np.nanmedian(B,axis=0); hole=np.isnan(med[...,0]); print('text px',int(anyT.sum()),'holes',int(hole.sum()))
    med[hole]=0; w=(~hole).astype(np.float32)
    x=med.copy(); known=~hole
    for _ in range(400):   # fill remaining holes from neighbours
        if known.all(): break
        s=np.zeros_like(x); c=np.zeros(known.shape,np.float32)
        for dy,dx in((0,1),(0,-1),(1,0),(-1,0)):
            k=np.roll(known,(dy,dx),(0,1)); s+=np.roll(x,(dy,dx),(0,1))*k[...,None]; c+=k
        n=(~known)&(c>0); x[n]=s[n]/c[n][:,None]; known|=n
    sm=x.copy()
    for _ in range(60): sm=np.where(hole[...,None],(np.roll(sm,1,0)+np.roll(sm,-1,0)+np.roll(sm,1,1)+np.roll(sm,-1,1))/4,x)
    return Image.fromarray(np.where(anyT[...,None],sm,base).clip(0,255).astype(np.uint8))
def word(t,font,size,fill,rot=0,stroke=0,sf=(20,28,10,255),jit=0,seed=1,track=0):
    """one word drawn letter by letter with slight jitter; returns cropped RGBA"""
    rnd=random.Random(seed); f=ImageFont.truetype(font,size); im=Image.new('RGBA',(int(f.getlength(t)+abs(track)*len(t))+size*2,size*3)); x=size*2
    lay=[]
    for ch in t:
        g=Image.new('RGBA',(size*3,size*3)); ImageDraw.Draw(g).text((size,size*0.8),ch,font=f,fill=fill,stroke_width=stroke,stroke_fill=sf)
        if jit: g=g.rotate(rnd.uniform(-jit,jit),Image.BICUBIC,center=(size*1.3,size*1.5))
        lay.append((g,int(x-size),int(rnd.uniform(-jit,jit)*size*0.008))); x+=f.getlength(ch)+track
    big=Image.new('RGBA',(int(x)+size*3,size*3+40))
    for g,a,b in lay: big.alpha_composite(g,(max(a,0),max(b+20,0)))
    if rot: big=big.rotate(rot,Image.BICUBIC,expand=True)
    return big.crop(big.getbbox())
def put(im,w,cx,cy): im.alpha_composite(w,(int(cx-w.width/2),int(cy-w.height/2)))
# watering can
for s in('','_Over'):
    fs=[f"{S}/tex/big_SPR_MainMenu_Button_ZenGarden{s}_{l}.png" for l in('EN','FR','DE','ES','BR','CHS','CHT','JA')]
    isT=lambda a:(a[...,0]>215)&(a[...,1]>215)&(a[...,2]>120)&(a[...,2]<225)&(np.indices(a.shape[:2])[0]>220) | (((a[...,:3].min(-1)>215)|(a[...,:3].max(-1)<75))&(np.indices(a.shape[:2])[0]>245)&(np.indices(a.shape[:2])[0]<408)&(np.indices(a.shape[:2])[1]>182)&(np.indices(a.shape[:2])[1]<395))
    p=plate(fs,isT,9); p.save(O+f'plate_zen{s}.png')
    for t,cy,sz in(('ДЗЕН',300,80),('САД',380,84)): put(p,word(t,HEAVY,sz,(255,250,190,255),4,7,(22,32,14,255),5,7),275,cy)
    p.save(O+f'SPR_MainMenu_Button_ZenGarden{s}_EN.png')
# store sign
fs=[L+f'SPR_Store_Sign_{l}.png' for l in('EN','FR','DE','ES','BR','CHS','CHT','JA')]
isT=lambda a:(a[...,1]>165)&(a[...,0]>200)&(a[...,2]<205)&(a[...,0]-a[...,2]>50)&(np.indices(a.shape[:2])[0]>330)
p=plate(fs,isT,5); p.save(O+'plate_sign.png')
w=word('ШТУКЕНЦІЇ',HEAVY,118,(250,248,170,255),0,0,jit=4,seed=3,track=6); put(p,w,735,432)
w=word('ШАЛЕНОГО ДЕЙВА',HEAVY,88,(245,205,45,255),0,0,jit=4,seed=5,track=4); put(p,w,735,565); p.save(O+'SPR_Store_Sign_EN.png')
# handwritten notes
K=(0,0,0,255)
def note(name,lines,size,sign,ssize=None,y0=10,gap=1.28,small=None):
    WH=Image.open(L+name+'.png').size
    while max(20+80+ImageFont.truetype(HAND,size).getlength(t) for t in lines)>WH[0]-15: size-=2
    if ssize is None or ssize>size: ssize=size
    while y0+len(lines)*size*gap+len(sign)*ssize*1.2>WH[1]-20: size-=2; ssize=min(ssize,size)
    im=Image.new('RGBA',WH); rnd=random.Random(name); y=y0
    def line(t,x,y,sz,right=False):
        f=ImageFont.truetype(HAND,sz)
        if right: x=im.width-20-f.getlength(t)
        assert x+f.getlength(t)<=im.width,(name,t,x+f.getlength(t))
        g=Image.new('RGBA',im.size); ImageDraw.Draw(g).text((x,y),t,font=f,fill=K,stroke_width=max(1,sz//60),stroke_fill=K)
        g=g.rotate(rnd.uniform(-.2,1.0),Image.BICUBIC,center=(x,y+sz)); im.alpha_composite(g)
    for i,t in enumerate(lines): line(t,20+(rnd.randint(20,80) if i else 0),y,size); y+=size*gap
    for t in sign: line(t,0,y,ssize or size,True); y+=(ssize or size)*1.2
    bb=im.getbbox(); assert y<im.height+size*.4,(name,'height',y,im.height); print(name,im.size,bb); im.save(O+name+'.png')
note('SPR_ZombieNote1_EN',['Здрастуйте,','Ми щас пачнем','масірований нападд','на ваш будинак.'],158,['Щиро ваші,','Зомбі'])
note('SPR_ZombieNote2_EN',['Здрастуйте,','Ми б хтіли зайти до вас','на північьний перекусс.','Як щодо марозива','і мізкіфф?'],134,['Щиро ваші,','Зомбі'],125)
note('SPR_ZombieNote3_EN',['Здрастуйте,','Ми чули, у вас вичірка','більо бассейна.','Це весило. Ми щас прийдем.'],142,['Щиро ваші,','Зомбі'])
note('SPR_ZombieNote4_EN',['Здрастуй,','Це твоя мамма. Будьласка,','прейди до мене на "каклєткі".','Двері не замикай','і газон не охороняй.'],114,['Щиро твоя,','Мама (не Зомбі)'])
note('SPR_Credits_ZombieNote_EN',['Ладна, ви вийграли.','Більше не їмо мізкіфф.','Тепер ми проста хочим','зняти з вами кліпп.'],126,['Щиро ваші,','Зомбі'],135)
note('SPR_ZombieNote_Help_Text_EN',['Довідка до гри Рослини і Зомбі','Коли прийдуть Зомбі, проста','седіть і нічьо не робіть.','Ви виграїте, коли Зомбі','дійдуть до вашої хатти.'],108,['-цю довітку вам принесли Зомбі'],62)
# Zomboss letter
e=Image.open(L+'SPR_Zombiefinalnote_EN.png').convert('RGBA'); im=Image.new('RGBA',e.size); d=ImageDraw.Draw(im); LB=S+'/donors/Lobster.ttf'; f=ImageFont.truetype(LB,80)
Y=5
for x,t in((40,'Домовласнику!'),(40,''),(40,'Ви не виконали нашої законної вимоги.'),(60,'Попереджаємо: якщо ви не скоритеся, ми будемо'),(75,'змушені вдатися до крайніх заходів.'),(75,'Негайно передайте нам свій будинок'),(80,'і мізки.')):
    assert x+f.getlength(t)<e.width,t; d.text((x,Y),t,font=f,fill=K); Y+=50 if not t else 100
d.text((860,790),'З повагою,',font=f,fill=K)
sg=e.crop((1180,870,1884,990)); im.alpha_composite(sg,(1150,880)); d.text((1130,1000),'Доктор Зомбос',font=ImageFont.truetype(LB,76),fill=K); im.save(O+'SPR_Zombiefinalnote_EN.png')
# The zombies ate your brains
def slime(size,rows,seed):
    W,H=size; rnd=random.Random(seed); m=Image.new('L',size); F=S+'/build/FNT_MonsterFonts-HouseofTerror.ttf'
    for t,(x0,y0,x1,y1),sw in rows:
        DROP=110 if 'Ї' in t else 0
        g=Image.new('L',(3600,900)); dd=ImageDraw.Draw(g); ft=ImageFont.truetype(F,560); x=60
        for ch in t:
            if ch=='Ї':
                w=ft.getlength('І'); [dd.ellipse((x+w/2+k*62-44,75,x+w/2+k*62+44,163),fill=255) for k in(-1,1)]
                dd.text((x,60+DROP),'І',font=ft,fill=255); x+=w+40; continue
            dd.text((x,60+DROP+rnd.randint(-22,22)),ch,font=ft,fill=255,stroke_width=sw,stroke_fill=255); x+=ft.getlength(ch)+30
        g=g.crop(g.getbbox()).resize((x1-x0,y1-y0),Image.LANCZOS); m.paste(g,(x0,y0))
        a=np.asarray(g)>127; dr=ImageDraw.Draw(m); x=12
        while x<a.shape[1]-12:
            c=np.nonzero(a[:,x])[0]
            if len(c) and c[-1]>a.shape[0]*.8:
                r=rnd.randint(9,17); ln=rnd.choice([25,40,55,80,105]); yb=y0+c[-1]-10; dr.rectangle((x0+x-r,yb-15,x0+x+r,yb+ln),fill=255); dr.ellipse((x0+x-r*1.25,yb+ln-r*1.6,x0+x+r*1.25,yb+ln+r*1.3),fill=255)
            x+=rnd.randint(38,85)
    m=m.filter(ImageFilter.GaussianBlur(7)).point(lambda v:max(0,min(255,(v-105)*6)))
    out=m.filter(ImageFilter.MaxFilter(15)).filter(ImageFilter.GaussianBlur(1.5)); im=Image.new('RGBA',size); im.paste((38,66,8,255),(0,0),out)
    yy=np.linspace(0,1,H)[:,None]; col=np.stack([np.repeat(175-40*yy,W,1),np.repeat(250-38*yy,W,1),np.repeat(0*yy+12,W,1)],-1)
    ma=np.asarray(m).astype(np.float32)/255; sh=np.asarray(ImageChops.offset(m.filter(ImageFilter.GaussianBlur(9)),-9,-11)).astype(np.float32)/255; lo=np.asarray(ImageChops.offset(m.filter(ImageFilter.GaussianBlur(9)),9,12)).astype(np.float32)/255
    dark=np.clip(1-sh,0,1)*ma; light=np.clip(1-lo,0,1)*ma; col=col*(1-.38*dark[...,None]); hl=np.clip((light-.45)*3,0,1)[...,None]*.75; col=col*(1-hl)+np.array([240,255,170])*hl
    im.alpha_composite(Image.fromarray(np.dstack([col.clip(0,255),ma*255]).astype(np.uint8))); return im
e=Image.open(L+'SPR_zombieswon_EN.png'); slime(e.size,[('ЗОМБІ',(60,40,1890,500),8),('З’ЇЛИ ВАШІ',(110,640,1850,985),0),('МІЗКИ!',(60,1110,1930,1830),8)],4).save(O+'SPR_zombieswon_EN.png')
fs=sorted(glob.glob(O+'*.png')); c=520; sh=Image.new('RGB',(3*c,((len(fs)+2)//3)*c),(125,125,155)); d=ImageDraw.Draw(sh)
for i,p in enumerate(fs): im=Image.open(p); assert im.mode=='RGBA'; im.thumbnail((c-10,c-25)); sh.paste(im,(i%3*c+5,i//3*c+20),im); d.text((i%3*c+5,i//3*c+4),p.split('\\')[-1].split('/')[-1])
sh.save(S+'/tex/artua_sheet.png')
