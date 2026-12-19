"""Writes src/fomod/ModuleConfig.xml and info.xml from the table below: python tools/installer/make_fomod.py
Every page exists twice (English, Russian) and is shown for the language picked on the first page. Options only set a
flag; the folders are installed by conditions that also check the language, so a hidden page never installs anything."""
import json, os
from xml.sax.saxutils import escape, quoteattr

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
VERSION = json.load(open(os.path.join(ROOT, 'mod.json'), encoding='utf-8'))['version']
NAME = 'PDA Expanded'

ANY, ONE, MAX1, ALL = 'SelectAny', 'SelectExactlyOne', 'SelectAtMostOne', 'SelectAll'
REC, OPT, REQ = 'Recommended', 'Optional', 'Required'

# option: key, default, picture, (en name, ru name), (en text, ru text), [(folder, priority)]
def o(key, default, picture, name, text, *folders):
    return dict(key=key, default=default, picture=picture, name=name, text=text,
                folders=[f if isinstance(f, tuple) else (f, 0) for f in folders])

# A FOMOD plugin has one picture only (MO2 shows no more), so each option has exactly one.

# page: (en, ru), condition flags, [(group en, group ru, type, [options])]
PAGES = [
    (('Better Tasklist and Better Contacts', 'Better Tasklist и Better Contacts'), {}, [('Tasks in the PDA', 'Задания в КПК', ANY, [
        o('tasklist', REC, 'shot_tasklist_a.jpg', ('Better Tasklist', 'Better Tasklist (список заданий)'), (
            'Adds a list of your tasks to the PDA map tab, with filters. You can make a task active, show it on the map, turn it in or abandon it. With Better Contacts the Turn in and Cancel buttons open the conversation with the giver there; without it they act at once. A task turned in from the PDA pays money in place of reward items: the whole reward comes in one message, rounded up to 50. All patches are included. Based on PDA My Tasks2 by ONLYTILT; disable that mod.',
            'Добавляет на вкладку карты КПК список ваших заданий с фильтрами. Задание можно сделать активным, показать на карте, сдать или отменить. С Better Contacts кнопки «Сдать» и «Отменить» открывают там разговор с заказчиком, без него срабатывают сразу. При сдаче из КПК вместо предметов выплачиваются деньги: вся награда приходит одним сообщением и округляется вверх до 50. Все патчи уже включены. Основано на PDA My Tasks2 от ONLYTILT, отключите этот мод.'),
          '10 Better Tasklist', '12 Task Rules'),
        o('contacts', REC, 'shot_contacts_list.jpg', ('Better Contacts', 'Better Contacts (контакты)'), (
            'A new Contacts tab: the people who gave you tasks, people you talked to and people nearby, with role, place, reputation and restock time, "Show on map" and pins. Tasks are turned in and cancelled there in a conversation with the NPC, with the lines of the talk in person; storyline tasks ask you to come in person. A task turned in from the PDA pays money in place of reward items, as in Better Tasklist. Works with or without Better Tasklist.',
            'Новая вкладка «Контакты»: те, кто дал вам задания, с кем вы говорили и кто рядом, с ролью, местом, репутацией и временем обновления товара, кнопкой «Показать на карте» и закреплением. Задания сдаются и отменяются там в разговоре с персонажем, его словами, как при личной встрече; по сюжетным заданиям вас просят прийти лично. При сдаче из КПК вместо предметов выплачиваются деньги, как в Better Tasklist. Работает с Better Tasklist и без него.'),
          '11 Better Contacts', '12 Task Rules')])]),
    (('Better Taskboard', 'Better Taskboard'), {}, [
        ('Taskboard', 'Доска заданий', ANY, [
            o('taskboard', REC, 'shot_taskboard.jpg', ('Better Taskboard', 'Better Taskboard (доска заданий)'), (
                'A redesigned PDA taskboard: task cards with portraits, pictures and reward estimates, and a choice of bounty targets and stashes. Tasks are cancelled in Better Tasklist, Better Contacts or in person. Fixes are included: long text stays inside its box, fetch tasks name the right item. Pictures of kill targets are black and white. Based on PDA Taskboard Redesign 1.3 by 1xaxa; disable that mod and Taskboard Redesign Fixes.',
                'Переделанная доска заданий КПК: карточки с портретами, картинками и примерной наградой, выбор цели охоты и тайника. Задания отменяются в Better Tasklist, Better Contacts или лично. Исправления включены: длинный текст не вылезает за рамку, в заданиях «принеси предмет» указан верный предмет. Картинки целей в заказах на убийство чёрно-белые. Основано на PDA Taskboard Redesign 1.3 от 1xaxa, отключите его и Taskboard Redesign Fixes.'),
              '20 Better Taskboard', '05 Black and white targets')]),
        ('Task cards', 'Карточки заданий', ANY, [
            o('frames', REC, 'frames.jpg', ('Icon frames', 'Рамки для картинок'), (
                'A thin frame with a cut corner around portraits and pictures on task cards, PDA notifications, the Contacts tab and the Encyclopedia.',
                'Тонкая рамка со срезанным углом вокруг портретов и картинок на карточках заданий, в уведомлениях КПК, на вкладке «Контакты» и в справочнике.'), '04 Icon frames'),
            o('crosshair', REC, 'crosshair.jpg', ('Kill target crosshair', 'Прицел на цели'), (
                'A sniper crosshair over the face of a kill target. Needs Better Taskboard.',
                'Прицельная сетка на лице цели в заказах на убийство. Нужен Better Taskboard.'), '06 Kill target crosshair')])]),
    (('Expanded PDA Statistic', 'Expanded PDA Statistic'), {}, [('Expanded PDA Statistic', 'Expanded PDA Statistic', ANY, [
        o('statistic', REC, 'shot_stat_main.jpg', ('Expanded PDA Statistic', 'Expanded PDA Statistic (статистика)'), (
            'A new Statistics tab like in Shadow of Chernobyl: kills by mutant, faction and rank, deaths, money and more. The Encyclopedia marks articles you have read. Co-author: qqq (SoC style PDA statistic window). Replaces SoC style PDA statistic window; its saved data is kept.',
            'Новая вкладка статистики, как в «Тени Чернобыля»: убийства по видам мутантов, группировкам и рангам, смерти, деньги и другое. В справочнике отмечаются прочитанные статьи. Соавтор: qqq (SoC style PDA statistic window). Заменяет SoC style PDA statistic window, накопленные данные сохраняются.'),
          '30 Expanded PDA Statistic')])]),
    (('PDA Relations Redesign', 'PDA Relations Redesign: отношения'), {}, [('PDA Relations Redesign', 'PDA Relations Redesign', ANY, [
        o('relations', REC, 'shot_relations_a.jpg', ('PDA Relations Redesign', 'PDA Relations Redesign (отношения)'), (
            'A clearer Relations tab: your row with the attitude of the factions to you, faction patches, symbols or numbers, details on hover and your companions.',
            'Понятная вкладка отношений: ваша строка с отношением группировок к вам, нашивки, значки или числа, подробности при наведении и спутники.'),
          '35 PDA Relations Redesign')])]),
    (('PDA Notes', 'PDA Notes: заметки'), {}, [('PDA Notes', 'PDA Notes', ANY, [
        o('notes', REC, 'shot_notes_window.jpg', ('PDA Notes', 'PDA Notes (заметки)'), (
            'Write your own notes in sections. The window opens with the Home key (change it in MCM); the notes can also be read in the PDA Encyclopedia. Notes are stored in the save game.',
            'Пишите свои заметки и раскладывайте их по разделам. Окно открывается клавишей Home (меняется в MCM), прочитать заметки можно и в справочнике КПК. Заметки хранятся в сохранении.'),
          '40 PDA Notes')])]),
    (('Expanded Notification Sounds', 'Expanded Notification Sounds'), {}, [('Expanded Notification Sounds', 'Expanded Notification Sounds', ANY, [
        o('sounds', REC, 'shot_sounds.jpg', ('Expanded Notification Sounds', 'Expanded Notification Sounds (звуки)'), (
            'Choose the sound and volume of every type of PDA notification in MCM, or mute it. 11 new sounds and 15 slots for your own. Nothing changes until you pick a sound.',
            'В MCM можно выбрать звук и громкость для каждого типа уведомлений КПК или выключить его. 11 новых звуков и 15 мест для своих. Пока вы ничего не выбрали, звуки остаются прежними.'),
          '50 Expanded Notification Sounds')])]),
    (('Simplified Personal Adjustable Waypoints', 'Simplified Personal Adjustable Waypoints: метки на карте'), {}, [('Simplified Personal Adjustable Waypoints', 'Simplified Personal Adjustable Waypoints', ANY, [
        o('pins', REC, None, ('Simplified Personal Adjustable Waypoints', 'Simplified Personal Adjustable Waypoints (метки)'), (
            'A lighter version of the mod "Personal Adjustable Waypoint" by CatsPaw (original mod: CatsPaw). I kept only the waypoint and the pins on the map and left out the features of the original that I find excessive, to my own taste: HUD markers, hotkeys, cartography mode, map ping, the autotag reticle, pin colours, locks and the big icon sets. Right-click the PDA map to set, move or cancel a waypoint, or to add a pin with an optional name (shown above it), an optional description (shown when the mouse is over it) and one of ten icons; edit or remove pins the same way. Fair Fast Travel cannot travel to new pins. Disable "330- Personal Adjustable Waypoint - Catspaw".',
            'Облегчённая версия мода «Personal Adjustable Waypoint» от CatsPaw (оригинальный мод: CatsPaw). Я оставил только путевую точку и метки на карте, а всё, что в оригинале на мой вкус лишнее, убрал: метки на экране, горячие клавиши, режим картографии, «пинг» карты, прицел автометок, цвета меток, замки и большие наборы значков. Правой кнопкой по карте КПК ставится, переносится и отменяется путевая точка, а также добавляется метка с необязательным названием (над меткой), необязательным описанием (при наведении мыши) и одним из десяти значков; метки меняются и удаляются так же. Fair Fast Travel не может перемещаться к новым меткам. Отключите «330- Personal Adjustable Waypoint - Catspaw».'),
          '65 Waypoint and Map Pins')])]),
    (('Map Zoom', 'Map Zoom: приближение карты'), {}, [('Map Zoom', 'Map Zoom', ANY, [
        o('zoom', REC, 'shot_map_zoom.jpg', ('Map Zoom', 'Map Zoom (приближение карты)'), (
            'Lets you zoom the PDA map in much closer. The limit is set in MCM, page PDA Expanded, from 6 (unmodded) to 30; 27 by default. A change works after a game restart. Replaces Advanced map scale in the PDA.',
            'Карту КПК можно приближать намного сильнее. Предел настраивается в MCM на странице PDA Expanded: от 6 (как в игре) до 30, по умолчанию 27. Изменение действует после перезапуска игры. Заменяет Advanced map scale in the PDA.'),
          '60 Map Zoom')])]),
    (('HD Map', 'HD Map: карта высокого качества'), {}, [
        ('Maps', 'Карты', ONE, [
            o('map_none', OPT, 'map_none_{l}.jpg', ('None: keep your maps', 'Не менять карты'), (
                'No map is installed: the game keeps the maps it has. The two choices below do nothing.',
                'Карты не ставятся: в игре остаются те, что есть. Два следующих выбора ничего не меняют.')),
            o('map_light', OPT, 'map_res_{l}.jpg', ('HD maps, default resolution', 'HD карты, обычное разрешение'), (
                "Improved PDA maps of all levels and of the whole Zone in the resolution of the game's maps: level maps up to 2048 px, the global map 4096x8192. Takes less video memory. Needs DirectX 10/11. HD Map by Invertlook.",
                'Улучшенные карты КПК всех локаций и всей Зоны в разрешении карт игры: локации до 2048 px, общая карта 4096x8192. Занимают меньше видеопамяти. Нужен DirectX 10/11. HD Map: Invertlook.')),
            o('map_sharp', REC, 'map_res_{l}.jpg', ('HD maps, upscaled resolution', 'HD карты, увеличенное разрешение'), (
                'The same maps in up to twice the resolution on each side: level maps up to 4096 px, the global map 8192x16384. Sharper when you zoom in, takes about four times the video memory. Needs DirectX 10/11. HD Map by Invertlook.',
                'Те же карты в разрешении до двух раз выше по каждой стороне: локации до 4096 px, общая карта 8192x16384. Чётче при приближении, занимают примерно вчетверо больше видеопамяти. Нужен DirectX 10/11. HD Map: Invertlook.'))]),
        ('Meadow (Pole) level', 'Локация «Поляна»', ONE, [
            o('meadow_default', REC, 'meadow_{l}.jpg', ('Default GAMMA Meadow', 'Поляна из обычной GAMMA'), (
                'Pick this if you do not use the mod "S.T.A.L.K.E.R. Anomaly Redux X Meadow".',
                'Выбирайте, если у вас нет мода «S.T.A.L.K.E.R. Anomaly Redux X Meadow».')),
            o('meadow_redux', OPT, 'meadow_{l}.jpg', ('GAMMA + mod "Redux X Meadow" (enable ONLY with "RxM" mod)', 'GAMMA + мод «Redux X Meadow» (включать ТОЛЬКО с модом «RxM»)'), (
                'The Meadow map made for the level of "S.T.A.L.K.E.R. Anomaly Redux X Meadow". Pick this only if you use that mod.',
                'Карта Поляны для локации из мода «S.T.A.L.K.E.R. Anomaly Redux X Meadow». Выбирайте, только если он у вас установлен.'))]),
        ('Clouds', 'Облака', ONE, [
            o('clouds', REC, 'clouds_{l}.jpg', ('With clouds', 'С облаками'), (
                'Clouds lie over parts of the maps.', 'Части карт закрыты облаками.')),
            o('clear', OPT, 'clouds_{l}.jpg', ('Without clouds', 'Без облаков'), (
                'The maps show the whole ground.', 'На картах видна вся местность.'))])]),
    (('HD PDA pictures', 'HD картинки КПК'), {}, [
        ('Pictures', 'Картинки', ANY, [
            o('hd', REC, 'hd.jpg', ('HD icons and task pictures', 'HD иконки и картинки заданий'), (
                "Sharper versions of the game's pictures: notifications, achievements, money, items and tasks.",
                'Чёткие версии картинок игры: уведомления, достижения, деньги, предметы и задания.'), '01 HD pictures'),
            o('quest', REC, 'quest_items.jpg', ('Exact quest item pictures', 'Картинки нужных предметов'), (
                '"Bring item" quests show the exact item, hunting quests show the mutant.',
                'В заданиях «принеси предмет» показан именно нужный предмет, в заданиях на охоту показан сам мутант.'), '02 Quest item pictures'),
            o('npcfix', REC, 'npc_portraits_{l}.jpg', ('NPC portraits fix', 'Исправление портретов NPC'), (
                "NPCs from Dux's Innemurable Characters Kit (base GAMMA) get a face of the same faction instead of an emblem. Works after a game restart.",
                "NPC из Dux's Innemurable Characters Kit (есть в базовой GAMMA) получают лицо своей группировки вместо эмблемы. Действует после перезапуска игры."), '08 NPC portraits fix')]),
        ('Picture style', 'Стиль картинок', ANY, [
            o('scanlines', REC, 'scanlines.jpg', ('Scanlines and softer colours', 'Полосы развёртки и мягкие цвета'), (
                'HD icons, task and quest item pictures get faint scanlines and softer colours, like KVMA Portraits Overhaul. Left: without, right: with it.',
                'HD иконки, картинки заданий и предметов получают лёгкие полосы развёртки и мягкие цвета, как в KVMA Portraits Overhaul. Слева без эффекта, справа с ним.'), ('09 Scanline style', 1))])]),
    (('Fatal Error: do you use it?', 'Fatal Error: он у вас установлен?'), {}, [('Fatal Error 1.7.9.6 by Ncenka', 'Fatal Error 1.7.9.6 от Ncenka', ONE, [
        o('nofe', REC, 'skip_{l}.jpg', ('No', 'Нет'), (
            'Skip the Fatal Error pages.', 'Пропустить страницы Fatal Error.')),
        o('fe', OPT, 'tiers_limit_{l}.jpg', ('Yes, install the patches', 'Да, установить патчи'), (
            'Only with Fatal Error 1.7.9.6: without it the game will not work. Adds the tier limits (turning in tasks from the PDA, the RF receiver app and Artefact Almanac need an HP iPAQ h1945 or a higher tier) and a "Back to Launcher" button in the RF receiver app, and gives the launcher icons one style. The patches connect Fatal Error with Better Tasklist (PDA My Tasks2), Artefact Almanac, 413 Milspec PDA and HD Inventory Icons Framework; none of them is required. Replaces Fatal Error Patches and Improvements.',
            'Только вместе с Fatal Error 1.7.9.6: без него игра не заработает. Добавляет ограничения по тиру (для сдачи заданий из КПК, радиоприёмника и Artefact Almanac нужен HP iPAQ h1945 или КПК более высокого тира) и кнопку «Назад в меню» в радиоприёмнике и приводит иконки меню приложений к одному виду. Патчи связывают Fatal Error с Better Tasklist (PDA My Tasks2), Artefact Almanac, 413 Milspec PDA и HD Inventory Icons Framework; ни один из них не обязателен. Заменяет Fatal Error Patches and Improvements.'),
          '80 FE PDA App Access', '90 FE Grey Almanac Icon', '98 FE No BIOS Frame')])]),
    (('Fatal Error: PDA items', 'Fatal Error: предметы КПК'), {'fe': 1}, [
        ('PDA item icons', 'Иконки КПК', ONE, [
            o('icons', REC, 'tiers-on.png', ('New PDA icons', 'Новые иконки КПК'), (
                'Rendered icons for every Fatal Error PDA. Badges, size and resolution are on the next page.',
                'Иконки-рендеры для всех КПК из Fatal Error. Значки, размер и разрешение выбираются на следующей странице.')),
            o('keepicons', OPT, 'keep_{l}.jpg', ('Keep my current icons', 'Оставить мои иконки'), (
                'PDA icons stay as Fatal Error or your icon mod sets them.',
                'Иконки КПК остаются такими, как их задаёт Fatal Error или ваш мод на иконки.'))]),
        ('PDA names', 'Названия КПК', ANY, [
            o('names', REC, 'model-names.png', ('Model names', 'Названия моделей'), (
                'Version 0.1, v2.0 and v3.1 become HP iPAQ h1930, Dell Axim X51v and Juniper Archer Field PC.',
                'Версии 0.1, 2.0 и 3.1 получают названия HP iPAQ h1930, Dell Axim X51v и Juniper Archer Field PC.'), '85 FE PDA Model Names'),
            o('milspec', REC, 'milspec_{l}.jpg', ('Milspec PDA names in MCM', 'Названия в MCM Milspec PDA'), (
                'The Milspec PDA page in MCM uses the same model names.',
                'На странице Milspec PDA в MCM используются те же названия моделей.'), '91 FE Milspec PDA Model Names')])]),
    (('Fatal Error: icon style', 'Fatal Error: вид иконок'), {'fe': 1, 'icons': 1}, [
        ('Tier badges', 'Значки тира', ONE, [
            o('tier', REC, 'tiers-on.png', ('With tier badges', 'Со значками тира'), ('Every PDA shows its tier.', 'На каждом КПК виден его тир.')),
            o('notier', OPT, 'tiers-off.png', ('Without tier badges', 'Без значков тира'), ('Only the PDA itself.', 'Только сам КПК.'))]),
        ('Icon size', 'Размер иконок', ONE, [
            o('s1', REC, 'size-1x1.png', ('1x1', '1x1'), ('Must match "FE - PDA Icons" in the Fatal Error installer: 1x1.', 'Должен совпадать с пунктом «FE - PDA Icons» в установщике Fatal Error: 1x1.')),
            o('s2', OPT, 'size-2x1.png', ('2x1', '2x1'), ('Must match "FE - PDA Icons" in the Fatal Error installer: 2x1.', 'Должен совпадать с пунктом «FE - PDA Icons» в установщике Fatal Error: 2x1.'))]),
        ('Icon resolution', 'Разрешение иконок', ONE, [
            o('r100', REC, 'icons_hd_{l}.jpg', ('HD Icons Framework (100 px)', 'HD Icons Framework (100 px)'), ('For builds with HD Inventory Icons Framework, GAMMA included.', 'Для сборок с HD Inventory Icons Framework, в том числе GAMMA.')),
            o('r50', OPT, 'icons_nonhd_{l}.jpg', ('Standard (50 px)', 'Обычное (50 px)'), ('For builds without HD Inventory Icons Framework.', 'Для сборок без HD Inventory Icons Framework.'))])]),
    (('Fatal Error: fixes', 'Fatal Error: исправления'), {'fe': 1}, [
        ('PDA screen', 'Экран КПК', ANY, [
            o('advantech', OPT, 'advantech-zoom-before.jpg', ('Fix Advantech zoom', 'Исправить приближение Advantech'), (
                'Only for Fatal Error\'s "New PDA 3D Models" in GAMMA. The Advantech P37B screen is no longer cut off when zoomed in. The picture shows it before the fix.',
                'Только для варианта «New PDA 3D Models» в Fatal Error с GAMMA. Экран Advantech P37B больше не обрезается при приближении. На картинке вид до исправления.'), '88 FE Advantech Zoom Fix')])]),
    (('Living Devices', 'Living Devices'), {}, [('Patch for Living Devices v1.6 by Erandis', 'Патч для Living Devices v1.6 от Erandis', ANY, [
        o('living', OPT, 'shot_living_after.jpg', ('Living Devices patch', 'Патч для Living Devices'), (
            'Requires the mod Living Devices v1.6 by Erandis. The patch only corrects the glow of that mod: the PDA screen no longer lights what is behind it, and broken or switched-off devices do not glow. Without Living Devices it does nothing useful. Keep PDA Expanded below Living Devices in MO2.',
            'Нужен мод Living Devices v1.6 от Erandis. Патч лишь исправляет свечение из этого мода: экран КПК не освещает то, что за ним, а сломанные и выключенные приборы не светятся. Без Living Devices он ничего полезного не делает. В MO2 поставьте PDA Expanded ниже Living Devices.'), '100 FE Living Devices Patch')])]),
]

# icon folders depend on three choices: (badges, size, resolution) -> picture folder, config folder
ICONS = {('notier', 's1', 'r100'): ('81 FE 1x1 No Tier', '86 FE 1x1 Config'), ('notier', 's2', 'r100'): ('82 FE 2x1 No Tier', '87 FE 2x1 Config'),
         ('tier', 's1', 'r100'): ('83 FE 1x1 With Tier', '86 FE 1x1 Config'), ('tier', 's2', 'r100'): ('84 FE 2x1 With Tier', '87 FE 2x1 Config'),
         ('notier', 's1', 'r50'): ('92 FE 1x1 No Tier Non-HD', '96 FE 1x1 Config Non-HD'), ('notier', 's2', 'r50'): ('93 FE 2x1 No Tier Non-HD', '97 FE 2x1 Config Non-HD'),
         ('tier', 's1', 'r50'): ('94 FE 1x1 With Tier Non-HD', '96 FE 1x1 Config Non-HD'), ('tier', 's2', 'r50'): ('95 FE 2x1 With Tier Non-HD', '97 FE 2x1 Config Non-HD')}

# HD Map: (resolution, Meadow level, clouds) -> folders; 'map_none' installs nothing
def maps(res, meadow, sky):
    r = 'HD Map ' + res
    number = dict(Light=(70, 72, 73, 76, 77), Sharp=(71, 74, 75, 78, 79))[res]
    return [('%d %s' % (number[0], r), 0), ('%d %s %s' % (number[1 if sky == 'Clouds' else 2], r, sky), 0),
            ('%d %s Meadow%s' % (number[3 if meadow == 'default' else 4], r, '' if meadow == 'default' else ' Redux X'), 0)]

MAPS = {('map_' + res.lower(), 'meadow_' + meadow, sky.lower()): maps(res, meadow, sky)
        for res in ('Light', 'Sharp') for meadow in ('default', 'redux') for sky in ('Clouds', 'Clear')}

out = []
def w(depth, text): out.append('  ' * depth + text)

def flags(depth, lang, keys):
    w(depth, '<flagDependency flag="lang" value="%s" />' % lang)
    for k in keys:
        w(depth, '<flagDependency flag="%s_%s" value="on" />' % (lang, k))

def option(lang, opt, flag):
    i = 0 if lang == 'en' else 1
    picture = opt['picture'] and opt['picture'].replace('{l}', lang)    # None: the option has no picture
    assert picture is None or os.path.exists(os.path.join(ROOT, 'src', 'fomod', 'images', picture)), picture
    w(5, '<plugin name=%s>' % quoteattr(opt['name'][i]))
    w(6, '<description>%s</description>' % escape(opt['text'][i]))
    if picture:
        w(6, '<image path="fomod\\images\\%s" />' % picture)
    w(6, '<conditionFlags><flag name="%s">%s</flag></conditionFlags>' % flag)
    w(6, '<typeDescriptor><type name="%s" /></typeDescriptor>' % opt['default'])
    w(5, '</plugin>')

def step(name, conditions, groups):
    w(2, '<installStep name=%s>' % quoteattr(name))
    if conditions:
        w(3, '<visible>')
        w(4, '<dependencies operator="And">')
        flags(5, *conditions)
        w(4, '</dependencies>')
        w(3, '</visible>')
    w(3, '<optionalFileGroups order="Explicit">')
    for group_name, kind, options in groups:
        w(4, '<group name=%s type="%s"><plugins order="Explicit">' % (quoteattr(group_name), kind))
        for args in options:
            option(*args)
        w(4, '</plugins></group>')
    w(3, '</optionalFileGroups>')
    w(2, '</installStep>')

def pattern(lang, keys, folders):
    for f, _ in folders:
        assert os.path.isdir(os.path.join(ROOT, 'src', f, 'gamedata')), f
        used.add(f)
    w(3, '<pattern>')
    w(4, '<dependencies operator="And">')
    flags(5, lang, keys)
    w(4, '</dependencies>')
    w(4, '<files>')
    for f, priority in folders:
        w(5, '<folder source="%s\\gamedata" destination="gamedata" priority="%d" />' % (f, priority))
    w(4, '</files>')
    w(3, '</pattern>')

ALWAYS = ['00 Core', '03 Offline portraits fix', '07 Larger message portraits', '99 FE Transparent Task Board Icon']    # 03, 07: always (MCM sets them); 99: only a launcher (Fatal Error, MAC) shows this icon
used = set(ALWAYS)
w(0, '<?xml version="1.0" encoding="UTF-8"?>')
w(0, '<!-- Written by tools/installer/make_fomod.py: change the table there -->')
w(0, '<config xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:noNamespaceSchemaLocation="http://qconsulting.ca/fo3/ModConfig5.0.xsd">')
w(1, '<moduleName>%s %s by Expand</moduleName>' % (NAME, VERSION))
w(1, '<moduleImage path="fomod\\images\\lang_en.jpg" />')
w(1, '<requiredInstallFiles>')
for f in ALWAYS:
    w(2, '<folder source="%s\\gamedata" destination="gamedata" priority="0" />' % f)
for f in ('README_EN.txt', 'README_RU.txt'):
    w(2, '<file source="%s" destination="%s" priority="0" />' % (f, f))
w(1, '</requiredInstallFiles>')
w(1, '<installSteps order="Explicit">')
step('Language / Язык', None, [('Language / Язык', ONE, [
    ('en', o('', REC, 'lang_en.jpg', ('English',) * 2, ('The installer pages are in English. The mod itself follows the language of the game.',) * 2), ('lang', 'en')),
    ('ru', o('', OPT, 'lang_ru.jpg', ('Русский',) * 2, ('Страницы установщика будут на русском. Язык самого мода зависит от языка игры.',) * 2), ('lang', 'ru'))])])
for lang in ('en', 'ru'):
    i = 0 if lang == 'en' else 1
    for names, needs, groups in PAGES:
        step(names[i], (lang, needs), [(g[i], g[2], [(lang, opt, ('%s_%s' % (lang, opt['key']), 'on')) for opt in g[3]]) for g in groups])
w(1, '</installSteps>')
w(1, '<conditionalFileInstalls><patterns>')
for lang in ('en', 'ru'):
    for names, needs, groups in PAGES:
        for g in groups:
            for opt in g[3]:
                if opt['folders']:
                    pattern(lang, list(needs) + [opt['key']], opt['folders'])
    for keys, folders in ICONS.items():
        pattern(lang, ['fe', 'icons'] + list(keys), [(f, 0) for f in folders])
    for keys, folders in MAPS.items():
        pattern(lang, keys, folders)
w(1, '</patterns></conditionalFileInstalls>')
w(0, '</config>')

def write(name, text):
    with open(os.path.join(ROOT, 'src', 'fomod', name), 'w', encoding='utf-8', newline='\r\n') as f:
        f.write(text + '\n')

write('ModuleConfig.xml', '\n'.join(out))
write('info.xml', '''<?xml version="1.0" encoding="UTF-8"?>
<fomod>
  <Name>%s</Name>
  <Author>Expand</Author>
  <Version>%s</Version>
</fomod>''' % (NAME, VERSION))
left = {d for d in os.listdir(os.path.join(ROOT, 'src')) if os.path.isdir(os.path.join(ROOT, 'src', d, 'gamedata'))} - used
assert not left, 'folders no option installs: %s' % left
pictures = {p for p in os.listdir(os.path.join(ROOT, 'src', 'fomod', 'images')) if p not in '\n'.join(out)}
print('pages:', len(PAGES) + 1, 'unused pictures:', pictures or 'none')
