import UnityPy,sys,json,re,struct,zlib,os,importlib.util,io
S,cat=sys.argv[1:3]; sys.stdout.reconfigure(encoding='utf-8')
L=lambda f:json.load(open(f'{S}/out/{f}',encoding='utf-8'))
ru=L('old_0.json'); R=L('reuse.json'); use=set(R['same']+R['changed'])
tags=lambda s:set(re.findall(r'\{[^}]*\}|<[^>]*>|%\w',s))
def clean(v,en):
    v=v.replace('\r\n','\n')
    if '{FLAVOR}' in v:
        a,f=v.split('{FLAVOR}',1)
        if f.count('\n')>en.split('{FLAVOR}',1)[-1].count('\n'): f=re.sub(r'\s*\n\s*',' ',f)
        v=a+'{FLAVOR}'+f
    return v
M=json.load(open('D:/PvZ_Replanted_Loc/text/ru_map.json',encoding='utf-8'))
BR,RD='<color=#8f431b>','<color=#cc241d>'
def paint(v):
    for a,c in(('{KEYWORD}',BR),('{KEYMETAL}',BR),('{FLAVOR}',BR),('{STAT}',RD),('{METAL}',RD)): v=v.replace(a,a+c)
    return v
# --- text
env=UnityPy.load(S+'/bundles/loc.bundle'); n=h=0; bad=[]
for o in env.objects:
    if o.type.name!='MonoBehaviour': continue
    t=o.read_typetree()
    if t['m_Name']!='PC_Loc_English': continue
    for x in t['Strings']:
        en0=x['Format']; k=x['Id'].strip('$'); b=k[:-7] if k.endswith('_HEADER') else ''
        if k in use:
            v=clean(ru[k],x['Format'])
            if x['Format'].startswith('{SHORTLINE}') and not v.startswith('{SHORTLINE}') and '{SHORTLINE}' in v: v=v[v.index('{SHORTLINE}'):]
            if tags(v)-tags(x['Format']): bad.append((k,tags(v)-tags(x['Format'])))
            x['Format']=v; n+=1
        elif b.endswith('_DESCRIPTION') and '{SHORTLINE}' in ru.get(b,''):
            v=ru[b].split('{SHORTLINE}')[0].strip()
            if v: x['Format']=re.sub(r'\s+',' ',v); h+=1
    left=[]
    E={x['Id']:x['Format'] for x in L('english.json')['Strings']}
    for x in t['Strings']:
        i=x['Id']
        if 'LEGAL' in i or i.startswith('$CREDITS') or i=='$LOCALE': continue
        if x['Format']==E[i]: x['Format']=M.get(x['Format'],x['Format'])
        for v in x['Overrides']: v['Format']=M.get(v['Format'],v['Format'])
        if '_DESCRIPTION' in i and '{SHORTLINE}' in x['Format']: x['Format']=paint(x['Format'])
        if i in('$COST','$WAIT_TIME'): x['Format']=BR+x['Format']+'</color>'
        for v in [x]+x['Overrides']:
            if re.search('[A-Za-z]{3}',re.sub(r'\{[^}]*\}|<[^>]*>|\[\$.*?\]','',v['Format'])) and not re.search('[а-яА-Я]',v['Format']): left.append((i,v['Format'][:50]))
    print('still latin',left)
    from fontTools.ttLib import TTFont
    used=set(''.join(x['Format'] for x in t['Strings'] if re.search('[а-яА-Я]',x['Format'])))-set('\n\r')
    for fn in('FNT_BrianneTod','FNT_DwarvenTodcraft','FNT_MonsterFonts-HouseofTerror','FNT_contb'): print(fn,'lacks',sorted(used-set(map(chr,TTFont(f'{S}/build/{fn}.ttf').getBestCmap()))))
    o.save_typetree(t)
print('strings from GOTY',n,'headers',h,'unexpected tags',bad[:10])
open(S+'/build/loc.bundle','wb').write(env.file.save(packer='lz4'))
# --- fonts
env=UnityPy.load(S+'/bundles/fonts.bundle'); ob={o.path_id:o for o in env.objects}; grown=set()
for o in list(ob.values()):
    if o.type.name=='Font':
        t=o.read_typetree(); p=f"{S}/build/{t['m_Name']}.ttf"
        if os.path.exists(p):
            d=open(p,'rb').read(); t['m_FontData']=type(t['m_FontData'])(d) if isinstance(t['m_FontData'],(bytes,bytearray)) else list(d); o.save_typetree(t); print('font',t['m_Name'],len(d))
    elif o.type.name=='MonoBehaviour':
        t=o.read_typetree()
        if t['m_Name']=='FNT_MonsterFonts-HouseofTerror SDF':   # old quote glyphs are circles: drop them, the game takes new ones from the font file
            c=t['m_CharacterTable']; t['m_CharacterTable']=[x for x in c if x['m_Unicode'] not in(171,187)]; quotes=len(c)-len(t['m_CharacterTable']); o.save_typetree(t)
        if 'm_CharacterTable' in t and t['m_Name'].startswith(('FNT','pico')) and t['m_AtlasWidth']==1024:
            tp=t['m_AtlasTextures'][0]['m_PathID']; tx=ob[tp]; q=tx.read_typetree(); old=bytes(q['image data'])
            assert q['m_Width']==q['m_Height']==1024 and len(old)==1024*1024,(t['m_Name'],q['m_Width'],len(old))
            q['m_Width']=q['m_Height']=2048; q['m_CompleteImageSize']=2048*2048
            q['image data']=b''.join(old[y*1024:(y+1)*1024]+bytes(1024) for y in range(1024))+bytes(2048*1024); tx.save_typetree(q)
            t['m_AtlasWidth']=t['m_AtlasHeight']=2048
            t['m_FreeGlyphRects']+= [dict(m_X=1024,m_Y=0,m_Width=1023,m_Height=2047),dict(m_X=0,m_Y=1024,m_Width=1024,m_Height=1023)]
            o.save_typetree(t); grown.add(tp)
m=0
for o in ob.values():
    if o.type.name=='Material':
        t=o.read_typetree(); P=t['m_SavedProperties']; te=dict(P['m_TexEnvs']).get('_MainTex')
        if te and te['m_Texture']['m_PathID'] in grown:
            P['m_Floats']=[(k,2048.0 if k in('_TextureWidth','_TextureHeight') else v) for k,v in P['m_Floats']]; o.save_typetree(t); m+=1
assert quotes==2
print('atlases',len(grown),'materials',m)
open(S+'/build/fonts.bundle','wb').write(env.file.save(packer='lz4'))
# --- catalog
c=bytearray(open(cat,'rb').read())
for crc in(0xdb800f94,0x5fd9c40f):
    k=struct.pack('<I',crc); assert c.count(k)==1; i=c.index(k); c[i:i+4]=bytes(4)
open(S+'/build/catalog.bin','wb').write(c)
# --- verify by re-reading
for f in('loc','fonts'):
    a=UnityPy.load(f'{S}/bundles/{f}.bundle'); b=UnityPy.load(f'{S}/build/{f}.bundle')
    A={o.path_id:o.get_raw_data() for o in a.objects}; B={o.path_id:o for o in b.objects}; assert A.keys()==B.keys()
    ch=[B[i].read_typetree().get('m_Name') for i in A if A[i]!=B[i].get_raw_data()]
    print(f,'objects',len(B),'changed',len(ch),ch,'size',os.path.getsize(f'{S}/build/{f}.bundle'))
    if f=='loc':
        for o in b.objects:
            if o.type.name=='MonoBehaviour' and o.peek_name()=='PC_Loc_English':
                for x in o.read_typetree()['Strings']:
                    if x['Id'] in('$CATTAIL','$CATTAIL_DESCRIPTION','$CATTAIL_DESCRIPTION_HEADER'): print(x['Id'],repr(x['Format'])[:300])
