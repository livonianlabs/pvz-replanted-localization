# Plants vs. Zombies: Replanted — українська та російська локалізація

**[Українська](#українська) · [Русский](#русский) · [English](#english)**

**[⬇ Завантажити / Скачать / Download](../../releases)**: `PvZ_Replanted_UA_Setup_<версія>.exe` (українська) · `PvZ_Replanted_RU_Setup_<версия>.exe` (русский)

Steam: [посібник українською](https://steamcommunity.com/sharedfiles/filedetails/?id=3868082273) · [руководство на русском](https://steamcommunity.com/sharedfiles/filedetails/?id=3868082317)

---

## Українська

Неофіційний безкоштовний переклад для версії Steam: меню, рослини й зомбі, альманах, репліки Шаленого Дейва, магазин, міні-ігри, досягнення, записки зомбі. Не дослівний, а з грою слів: Рогокіт, Торохтій, Чавкабачок, Кукургармата, Імітабульба.

> Статус: **бета**. Увесь ігровий текст перекладено, триває вичитка в грі. Помилки пишіть в [Issues](../../issues).

**Встановлення**
1. Закрийте гру.
2. Запустіть `PvZ_Replanted_UA_Setup_<версія>.exe`. Папку гри він знаходить сам.
3. У грі має бути вибрана англійська мова: замість неї буде українська.

Інсталятор не має цифрового підпису, тому Windows може показати попередження SmartScreen: «Докладніше» → «Усе одно виконати».

**Повернути оригінал:** Пуск → «PvZ Replanted UA — повернути оригінал». Файли стають такими, як були.

**Після оновлення гри** переклад може зникнути, а інсталятор відмовиться працювати з новою версією й нічого не змінить. Тоді потрібна нова версія перекладу.

**Англійською лишилися:** логотип і вивіска Zombatar, угоди EA, імена та посади в титрах.

**Як зроблено:** переклад і перемальовані написи виконано ШІ (Claude) під керівництвом і з перевіркою людини. Можливі незграбні фрази.

---

## Русский

Неофициальный бесплатный перевод для версии Steam: меню, растения и зомби, альманах, реплики Безумного Дейва, магазин, мини-игры, достижения, записки зомби. В духе старой версии: с Кошкамышом, а не с рогозом.

> Статус: **бета**. Об ошибках пишите в [Issues](../../issues).

**Установка**
1. Закройте игру.
2. Запустите `PvZ_Replanted_RU_Setup_<версия>.exe`. Папку игры он находит сам.
3. В игре должен быть выбран английский язык: вместо него будет русский.

Установщик не подписан, поэтому Windows может показать предупреждение SmartScreen: «Подробнее» → «Выполнить в любом случае».

**Вернуть оригинал:** Пуск → «PvZ Replanted RU — вернуть оригинал». Файлы становятся такими, как были.

**После обновления игры** перевод может пропасть, а установщик откажется работать с новой версией и ничего не изменит. Тогда нужна новая версия перевода.

**На английском остались:** логотип и вывеска Zombatar, соглашения EA, имена и должности в титрах.

**Как сделано:** большая часть текста взята из старого русского перевода Plants vs. Zombies GOTY, спасибо его авторам. Новые строки Replanted и перерисованные надписи сделал ИИ (Claude) под руководством и с проверкой человека.

---

## English

Unofficial free Ukrainian and Russian fan translations for the Steam version of Plants vs. Zombies: Replanted. Close the game, run the installer for your language and keep the in-game language set to English: the translation replaces it. Either installer can be run over the other. The Start Menu shortcut restores the original files.

### How it works

- The installers contain only patches. `pvzpatch.exe` (source: `tools/pvzpatch.cs`) rebuilds the text, font and catalog files from your own copy of the game; the image bundle is patched the same way by the installer.
- Every original and result is checked by SHA-1. If the game version is different, nothing is changed.
- Originals are kept in `PvZR_RU_backup` in the game folder (both languages use the same folder).
- `tools/` holds the scripts used to make the translation, published for reference. They need files extracted from your own copy of the game, which are not included. `text/` holds our translation: all Ukrainian text and the new Russian strings.

### Fonts

Cyrillic letters were added to the game's fonts from Oswald, Russo One, Vollkorn SC and Shantell Sans ([SIL OFL 1.1](https://openfontlicense.org)) and Ubuntu Mono ([Ubuntu Font Licence](https://ubuntu.com/legal/font-licence)). Redrawn signs also use Lobster (SIL OFL 1.1).

## Trademarks

Plants vs. Zombies is a trademark of Electronic Arts Inc. This is an unofficial, non-commercial fan translation, not affiliated with or endorsed by EA or PopCap. Game content belongs to its owners.

## License

Code in `tools/` and `installer/`: [MIT](LICENSE) © Livonian Labs.
