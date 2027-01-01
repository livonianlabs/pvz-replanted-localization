import sys,json,re,glob,UnityPy,shutil
from fontTools.ttLib import TTFont
S,P=sys.argv[1:3]; B=S+'/buildUA'
src=json.load(open(P+'/text/ua_src.json',encoding='utf-8')); T={}
for f in sorted(glob.glob(P+'/text/ua/*.txt')):
    for l in open(f,encoding='utf-8'):
        n,t=l.rstrip('\n').split('|',1); T[int(n)]=t
SL='{SHORTLINE}'
def expand(t):
    if ' ^ ' not in t: return t.replace('\\n','\n')
    a,b=t.split(' ^ ',1); L=[]
    for x in filter(None,a.strip().split('¦')):
        if x=='~N': x='{NOCTURNAL}Спить удень'
        elif x=='~A': x='{AQUATIC}Садити лише у воду'
        elif x[0]!='{':
            x='{KEYWORD}'+(x.replace(':',':{STAT}',1) if ':' in x else x)
        L.append(x)
    return '\n'.join([SL]+L+([SL] if L else []))+'\n{FLAVOR}'+b.replace('\\n','\n')
tg=lambda s:sorted(re.findall(r'\{[^}]*\}|<[^>]*>|%\w|\[[^\]]*\]',s)); M={}; err=[]; long=[]
pl=lambda s:re.sub(r'\{[^}]*\}|<[^>]*>','',s)
for x in src:
    u=expand(T[x['n']]); M[x['en']]=u
    if tg(u)!=tg(x['en']): err.append((x['n'],x['id'],set(tg(u))^set(tg(x['en'])) or 'count'))
    if re.search('[ыэъёЫЭЪЁ]',u): err.append((x['n'],'RU letters',u[:60]))
    w=max(map(len,pl(u).split('\n'))); r=max(max(map(len,pl(s).replace('\\n','\n').split('\n'))) for s in(x['ru'],x['en']))
    if len(u)<90 and w>r*1.2 and w>r+3: long.append((x['n'],x['id'],r,w,u))
print('strings',len(M),'tag diffs',err); print('longer than RU/EN:'); [print('  ',*l) for l in long]
json.dump(M,open(P+'/text/ua_map.json','w',encoding='utf-8'),ensure_ascii=False,indent=0)
BR,RD='<color=#8f431b>','<color=#cc241d>'
def paint(v):
    for a,c in(('{KEYWORD}',BR),('{KEYMETAL}',BR),('{FLAVOR}',BR),('{STAT}',RD),('{METAL}',RD)): v=v.replace(a,a+c)
    return v
env=UnityPy.load(S+'/bundles/loc.bundle'); miss=[]; used=set()
for o in env.objects:
    if o.type.name!='MonoBehaviour' or o.peek_name()!='PC_Loc_English': continue
    t=o.read_typetree()
    for x in t['Strings']:
        i=x['Id']
        if 'LEGAL' in i or i.startswith('$CREDITS') or i=='$LOCALE': continue
        for v in [x]+x['Overrides']:
            f=v['Format']
            if f in M: v['Format']=M[f]; used|=set(pl(M[f]))
            elif re.search('[A-Za-z]{2}',pl(f)): miss.append((i,f[:60]))
        if '_DESCRIPTION' in i and SL in x['Format']: x['Format']=paint(x['Format'])
        if i in('$COST','$WAIT_TIME'): x['Format']=BR+x['Format']+'</color>'
    o.save_typetree(t)
print('untranslated',miss)
for fn in glob.glob(S+'/build/*.ttf'): print(re.split(r'[\\/]',fn)[-1],'lacks',sorted(used-set('\n')-set(map(chr,TTFont(fn).getBestCmap()))))
open(B+'/loc.bundle','wb').write(env.file.save(packer='lz4'))
for f in('fonts.bundle','catalog.bin'): shutil.copy(f'{S}/build/{f}',B)
env=UnityPy.load(B+'/fonts.bundle'); k=0   # old quote glyphs of the title font are circles: drop them, the game takes new ones from the font file
for o in env.objects:
    if o.type.name=='MonoBehaviour' and o.peek_name()=='FNT_MonsterFonts-HouseofTerror SDF':
        t=o.read_typetree(); c=t['m_CharacterTable']; t['m_CharacterTable']=[x for x in c if x['m_Unicode'] not in(171,187)]; k+=len(c)-len(t['m_CharacterTable']); print('font mode',t['m_AtlasPopulationMode']); o.save_typetree(t)
assert k==2; open(B+'/fonts.bundle','wb').write(env.file.save(packer='lz4'))
env=UnityPy.load(S+'/bundles/preload.bundle')
Q={'$CLICK_TO_START_EN':('КЛАЦНІТЬ МИШКОЮ!',['Натисніть <sprite=0>, щоб почати!','ТОРКНІТЬСЯ ЕКРАНА!']),'$LOADING_EN':('ВАНТАЖИМО...',[]),'$SPLASH_UI_PRESSTOSTART_EN':('Натисніть <sprite=0>, щоб почати!',[])}; n=0
for o in env.objects:
    if o.type.name=='MonoBehaviour' and o.peek_name()=='PC_Loc_Preload':
        t=o.read_typetree()
        for x in t['Strings']:
            if x['Id'] in Q:
                x['Format'],ov=Q[x['Id']]; n+=1; assert len(ov)==len(x['Overrides'])
                for a,b in zip(x['Overrides'],ov): a['Format']=b
        o.save_typetree(t)
assert n==3; open(B+'/preload.bundle','wb').write(env.file.save(packer='none'))
a={o.path_id:o.get_raw_data() for o in UnityPy.load(S+'/bundles/loc.bundle').objects}; b=UnityPy.load(B+'/loc.bundle').objects
print('loc changed',[o.peek_name() for o in b if o.get_raw_data()!=a[o.path_id]])
