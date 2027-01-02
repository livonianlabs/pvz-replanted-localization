# extra.py S LOC.bundle ru|ua : кнопки и заголовки титров/соглашений (запускать после build.py / build_ua.py)
import sys,UnityPy
S,F,L=sys.argv[1:4]; k=('ru','ua').index(L)
X={'CREDITS':('Титры','Титри'),'CREDITS_REPLAY_BUTTON':('ЕЩЁ РАЗ','ЩЕ РАЗ'),'CREDITS_MAIN_MENU_BUTTON':('ГЛАВНОЕ МЕНЮ','ГОЛОВНЕ МЕНЮ'),'CREDITS_PAUSE_HEADER':('ТИТРЫ НА ПАУЗЕ','ТИТРИ НА ПАУЗІ'),
'CREDITS_PAUSE_BODY':(['Щёлкните, чтобы смотреть титры дальше.\n\nПосмотреть их позже можно\nиз опций в главном меню.','Нажмите <sprite=0>, чтобы смотреть титры дальше.\n\nПосмотреть их позже можно\nиз опций в главном меню.','Коснитесь, чтобы смотреть титры дальше.\n\nПосмотреть их позже можно\nиз опций в главном меню.'],['Клацніть, щоб дивитися титри далі.\n\nПереглянути їх згодом можна\nз опцій у головному меню.','Натисніть <sprite=0>, щоб дивитися титри далі.\n\nПереглянути їх згодом можна\nз опцій у головному меню.','Торкніться, щоб дивитися титри далі.\n\nПереглянути їх згодом можна\nз опцій у головному меню.']),
'CREDITS_RESUME_BUTTON':('Смотреть дальше','Дивитися далі'),'CREDITS_PROGRAMMING':('Программирование','Програмування'),'CREDITS_ART':('Графика','Графіка'),'CREDITS_MUSIC_SOUND':('Музыка и звук','Музика і звук'),
'CREDITS_ROLES3':('ДИЗАЙН ИГРЫ\nПРОГРАММИРОВАНИЕ\nГРАФИКА\nМУЗЫКА И ЗВУК\nФОНЫ\nИНТЕРФЕЙС\nТЕКСТЫ','ДИЗАЙН ГРИ\nПРОГРАМУВАННЯ\nГРАФІКА\nМУЗИКА І ЗВУК\nТЛО\nІНТЕРФЕЙС\nТЕКСТИ'),
'CREDITS_ROLES5':('ДИРЕКТОР СТУДИИ\nГЛАВНЫЙ ТЕСТЕР\nТЕСТИРОВАНИЕ\nДВИЖОК POPCAP\nПРОДАВЕЦ СУРКОВ\nОСОБАЯ БЛАГОДАРНОСТЬ','ДИРЕКТОР СТУДІЇ\nГОЛОВНИЙ ТЕСТЕР\nТЕСТУВАННЯ\nРУШІЙ POPCAP\nПРОДАВЕЦЬ БАБАКІВ\nОКРЕМА ПОДЯКА'),
'CREDITS_ROLES7':('^ИЗДАНИЕ «ИГРА ГОДА»','^ВИДАННЯ «ГРА РОКУ»'),'CREDITS_ROLES9':('ПРОГРАММИРОВАНИЕ\nГРАФИКА\nПРОДЮСЕР\nТЕХНОМАГИЯ\nТЕСТИРОВАНИЕ','ПРОГРАМУВАННЯ\nГРАФІКА\nПРОДЮСЕР\nТЕХНОМАГІЯ\nТЕСТУВАННЯ'),'CREDITS_ROLES11':('^СПАСИБО ЗА ИГРУ!','^ДЯКУЄМО ЗА ГРУ!'),'CREDITS_TLP20':('Особая благодарность','Окрема подяка'),
'GENERAL_UI_PAGE':('Страница <alpha=#00>.','Сторінка <alpha=#00>.'),'LEGAL_BUTTON_LEGAL':('Соглашения','Угоди'),'LEGAL_HEADER_UA':('ПОЛЬЗОВАТЕЛЬСКОЕ СОГЛАШЕНИЕ','УГОДА КОРИСТУВАЧА'),'LEGAL_HEADER_PCP':('Конфиденциальность и cookie','Конфіденційність і cookie'),'LEGAL_ACCEPT':('Принять','Прийняти'),'LEGAL_DECLINE':('Отклонить','Відхилити')}
FIX=[('${SELL_PRICE}0','${SELL_PRICE}'),('Продам все по','Продам всё по'),('Максимальный\nстрайк:','Лучшая\nсерия:'),('Текущий страйк:','Текущая серия:'),('Вы сделали страйков:','Ваша серия:'),('Страйк:','Серия:')] if L=='ru' else []
env=UnityPy.load(F); n=0
for o in env.objects:
    if o.type.name=='MonoBehaviour' and o.peek_name()=='PC_Loc_English':
        t=o.read_typetree()
        for x in t['Strings']:
            for v in [x]+x['Overrides']:
                for a,b in FIX:
                    if a in v['Format']: v['Format']=v['Format'].replace(a,b); print('fix',x['Id'],repr(v['Format'][:70]))
            v=X.get(x['Id'].strip('$'))
            if not v: continue
            v=v[k]; v=[v] if isinstance(v,str) else v; assert len(v)==1+len(x['Overrides']),x['Id']; n+=1
            assert x['Format'].count('\n')==v[0].count('\n'),x['Id']
            for a,b in zip([x]+x['Overrides'],v): a['Format']=b
        o.save_typetree(t)
assert n==len(X),(n,len(X)); d=env.file.save(packer='lz4'); open(F,'wb').write(d); print(L,'extra strings',n)
