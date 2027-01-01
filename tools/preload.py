import UnityPy,sys
S=sys.argv[1]; sys.stdout.reconfigure(encoding='utf-8')
env=UnityPy.load(S+'/bundles/preload.bundle')
T={'$CLICK_TO_START_EN':('Щёлкните мышью!',['Нажмите <sprite=0>, чтобы начать!','КОСНИТЕСЬ ЭКРАНА!']),'$LOADING_EN':('ЗАГРУЗКА...',[]),'$SPLASH_UI_PRESSTOSTART_EN':('Нажмите <sprite=0>, чтобы начать!',[])}
for o in env.objects:
    if o.type.name=='MonoBehaviour' and o.peek_name()=='PC_Loc_Preload':
        t=o.read_typetree(); n=0
        for x in t['Strings']:
            if x['Id'] in T:
                x['Format'],ov=T[x['Id']]; n+=1; assert len(ov)==len(x['Overrides'])
                for a,b in zip(x['Overrides'],ov): a['Format']=b
        assert n==3; o.save_typetree(t)
open(S+'/build/preload.bundle','wb').write(env.file.save(packer='none'))
a=UnityPy.load(S+'/bundles/preload.bundle'); b=UnityPy.load(S+'/build/preload.bundle'); A={o.path_id:o.get_raw_data() for o in a.objects}
print('changed',[o.read_typetree()['m_Name'] for o in b.objects if o.get_raw_data()!=A[o.path_id]],'objects',len(A),len(b.objects))
