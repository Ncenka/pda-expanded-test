"""Writes the faction lines of the Contacts dialogue: python tools/contacts/make_lines.py
Edit the tables here, never ui_st_pdax_contacts_lines.xml. NPC: 3 lines per kind, player: 3 "ok" and 2 "where" lines;
the counts are VARIANTS in pdax_contacts.script."""
import os
from xml.sax.saxutils import escape
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'src', '10 Better Tasklist', 'gamedata', 'configs', 'text')

# faction: (story [(en, ru) x3], items [(en, ru) x3])
NPC = {
'stalker': ([
 ("Not over the PDA, brother. Drop by, we'll talk face to face.", "Не по КПК, брат. Заходи, с глазу на глаз поговорим."),
 ("That's a long story for a message. Come over, sit by the fire.", "Долгий разговор, не для сообщений. Приходи, посидим у костра."),
 ("Half the Zone reads these messages. Tell me in person.", "Эти сообщения пол-Зоны читает. Расскажешь при встрече.")], [
 ("Good stuff, but I can't pull it out of the screen. Bring it over.", "Дело хорошее, только из экрана я это не достану. Приноси."),
 ("Great! Bring it to me and we'll settle up, fair and square.", "Отлично! Неси ко мне, рассчитаемся по-честному."),
 ("Don't leave it in some stash, hand it to me yourself.", "Только по тайникам не прячь, отдай мне лично в руки.")]),
'trader': ([
 ("Business like this isn't discussed over the PDA. Come and see me.", "Такие дела по КПК не обсуждают. Загляни ко мне, поговорим лично."),
 ("Quiet! The network has ears. Come by and tell me everything.", "Тихо ты! У сети тоже уши есть. Зайдёшь и всё расскажешь."),
 ("Serious talk needs a serious meeting. You know where my counter is.", "Серьёзный разговор требует личной встречи. Где мой прилавок, ты знаешь.")], [
 ("Goods on the counter first, money after. Bring it here.", "Сначала товар на прилавок, потом деньги. Неси сюда."),
 ("I don't pay for pictures. Show me the goods in person.", "За картинки я не плачу. Товар покажешь лично."),
 ("Excellent. Bring it whole, and don't sell it to anyone on the way!", "Превосходно. Донеси в целости и никому по дороге не продай!")]),
'dolg': ([
 ("Not on an open channel. Report to me in person.", "Не по открытому каналу. Доложишь лично."),
 ("Duty has its order: reports are given face to face.", "В «Долге» порядок простой: доклад только при личной встрече."),
 ("This is restricted information. Come to me, then speak.", "Это информация для служебного пользования. Прибудешь, тогда и говори.")], [
 ("Received. Deliver it to me personally, no middlemen.", "Принято. Доставь мне лично, без посредников."),
 ("Until I have it in my hands, the order is not complete.", "Пока это не у меня в руках, приказ не выполнен."),
 ("Good work. Bring it in, I'll check it and sign it off.", "Хорошая работа. Неси, проверю и закрою задачу.")]),
'freedom': ([
 ("Dude, not over the PDA! Come around, we'll chat properly.", "Чувак, ну не по КПК же! Заваливайся, нормально потрещим."),
 ("Duty is surely listening in. Come over and tell me all about it.", "Долговцы наверняка слушают. Приходи, всё расскажешь."),
 ("Messages kill the mood, man. Drop in, I'll put the kettle on.", "Переписка весь кайф ломает. Заходи, чайник поставлю.")], [
 ("Awesome! Now just bring it here, it won't fly over by itself.", "Офигенно! Теперь тащи сюда, само оно не прилетит."),
 ("Cool, man. Swing by with it and take your share.", "Круто, чувак. Подваливай с этим добром и забирай свою долю."),
 ("No teleports yet, sorry. You'll have to carry it.", "Телепорты пока не изобрели, извини. Придётся донести.")]),
'csky': ([
 ("Let's not trust this to the network. Come to me, we'll talk.", "Не будем доверять это сети. Приходи, поговорим."),
 ("The Zone changes every hour, and so does the news. I need to hear it from you.", "Зона меняется каждый час. Мне нужно услышать всё от тебя самого."),
 ("This matters to all of Clear Sky. Tell me in person, please.", "Это важно для всего «Чистого неба». Расскажи мне лично.")], [
 ("Well done. Bring it carefully, we have to study it.", "Молодец. Неси осторожно, нам это ещё изучать."),
 ("Good. Come by with it, and watch the anomalies on the way.", "Хорошо. Приходи с находкой и смотри под ноги, кругом аномалии."),
 ("I need the thing itself, not a message about it. I'm waiting for you.", "Мне нужна сама вещь, а не сообщение о ней. Жду тебя.")]),
'ecolog': ([
 ("I'm afraid this requires a detailed talk. Please come to me.", "Боюсь, здесь нужна обстоятельная беседа. Загляните ко мне."),
 ("Such results can't be put into a short message. I expect you in person.", "Такие результаты не изложить в коротком сообщении. Жду вас лично."),
 ("This channel is not secure, colleague. Let us meet.", "Канал не защищён, коллега. Давайте встретимся.")], [
 ("Splendid! But things can't be sent over the network. Bring everything to me.", "Отлично! Но по сети вещи не передать. Принесите всё ко мне."),
 ("Please deliver it in person. And don't shake it, I beg you.", "Доставьте, пожалуйста, лично. И умоляю, не трясите."),
 ("Wonderful. The payment is ready, only the material is missing.", "Замечательно. Оплата готова, не хватает только материала.")]),
'killer': ([
 ("No details on the air. Meet me.", "Никаких подробностей в эфире. Встретимся лично."),
 ("Contracts are closed face to face. You know the rules.", "Контракты закрывают при встрече. Правила ты знаешь."),
 ("Delete this message. Come to me and we'll talk.", "Сотри это сообщение. Придёшь, тогда поговорим.")], [
 ("The goods in hand, then the payment. No exceptions.", "Товар из рук в руки, потом оплата. Без исключений."),
 ("Deliver it. No tail, no noise.", "Доставь. Без хвоста и без шума."),
 ("The client needs the item, not your word. Bring it.", "Заказчику нужна вещь, а не твоё слово. Неси.")]),
'army': ([
 ("This isn't for an open frequency! Report in person.", "Не для открытой частоты! Доложить лично."),
 ("Cut the chatter on the air. Come here and report properly.", "Отставить болтовню в эфире. Прибыть и доложить как положено."),
 ("Headquarters logs every message. Better come yourself.", "Штаб пишет каждое сообщение. Лучше приходи сам.")], [
 ("Hand it over in person, against a signature. Just kidding about the signature.", "Сдать лично, под роспись. Насчёт росписи шучу."),
 ("Deliver it to my post. And no questions at the checkpoint.", "Доставить ко мне на пост. И на КПП не болтать."),
 ("Received. Bring the items and you'll get what you're owed.", "Принял. Неси имущество, получишь, что причитается.")]),
'bandit': ([
 ("You nuts, writing about that? Come over, we'll have a word.", "Ты чё, такое в КПК писать? Подваливай, перетрём."),
 ("Matters like this are settled eye to eye, got it?", "Такие темы глаза в глаза решают, усёк?"),
 ("Don't flap your tongue on the network. Come and spill it.", "Не свети базар в сети. Придёшь и выложишь.")], [
 ("Sweet. Now drag the loot here, and no tricks.", "Ништяк. Тащи хабар сюда, и без фокусов."),
 ("No swag, no cash. Bring it, then we'll talk.", "Нет хабара, нет бабла. Принесёшь, тогда и побазарим."),
 ("Bring it yourself. And if something goes missing, I'll know.", "Сам принеси. И если чего не хватит, я узнаю.")]),
'monolith': ([
 ("The voice of the Monolith is not heard through a screen. Come.", "Глас Монолита не звучит через экран. Приди."),
 ("Stand before me, brother, and speak.", "Предстань предо мной, брат, и говори."),
 ("These words are not for the ears of the faithless. Come in person.", "Эти слова не для ушей неверных. Приди сам.")], [
 ("The offering must be brought by your own hands.", "Подношение должно быть принесено твоими руками."),
 ("The Monolith awaits its due. Deliver it.", "Монолит ждёт своего. Доставь."),
 ("Your faith is strong. Bring what you have found.", "Вера твоя крепка. Принеси то, что нашёл.")]),
'renegade': ([
 ("Shut it, we could be heard. Come over, then talk.", "Пасть закрой, нас слушать могут. Придёшь, тогда и говори."),
 ("I don't trust that toy of yours. Show your face.", "Не верю я этой игрушке. Покажись сам."),
 ("Who knows who's writing from your PDA? Come yourself.", "Почём я знаю, кто там с твоего КПК пишет? Приходи сам.")], [
 ("You have it? Prove it. Bring it here.", "У тебя? Докажи. Тащи сюда."),
 ("Bring it, and don't even think of keeping it.", "Неси и даже не думай себе оставить."),
 ("Goods first. I've been fooled by promises before.", "Сперва товар. Обещаниями меня уже кормили.")]),
'greh': ([
 ("The Zone hears all, but I must hear it from you. Come.", "Зона слышит всё, но я должен услышать это от тебя. Приди."),
 ("Such things are not trusted to a machine. Find me.", "Такое не доверяют машине. Найди меня."),
 ("Walk the path to me, and then we will speak.", "Пройди путь ко мне, тогда и поговорим.")], [
 ("The gift of the Zone is passed from hand to hand. Bring it.", "Дар Зоны передают из рук в руки. Принеси."),
 ("The Zone let you find it. Now carry it to me.", "Зона позволила тебе найти это. Теперь донеси до меня."),
 ("I am waiting. Do not let it fall into the hands of sinners.", "Я жду. Не дай этому попасть в чужие руки.")]),
'isg': ([
 ("Negative, this channel isn't cleared. Debrief in person.", "Отказ, канал не защищён. Доклад при личной встрече."),
 ("Keep radio discipline. Come in for a debriefing.", "Соблюдай радиомолчание. Жду на разбор задания."),
 ("Classified. We will discuss it on site.", "Информация закрытая. Обсудим на месте.")], [
 ("Copy. Bring the package to me, intact.", "Принял. Доставь груз мне, в целости."),
 ("Confirmed. Hand delivery only.", "Подтверждаю. Передача только из рук в руки."),
 ("Good job. Payment after the package is inspected.", "Хорошая работа. Оплата после осмотра груза.")]),
}
# faction: (ok x3, where x2)
ME = {
'stalker': ([("All right, I'll be there soon.", "Хорошо, скоро буду."), ("Got it, I'm on my way.", "Понял, уже иду."), ("Fine, put the kettle on.", "Ладно, ставь чайник.")],
 [("Where do I find you?", "Где тебя найти?"), ("Remind me where you are?", "Напомни, где ты сидишь?")]),
'dolg': ([("Understood. I'll report in person.", "Понял. Доложу лично."), ("Will do. I'm moving out.", "Есть. Выдвигаюсь."), ("Accepted. Wait for me.", "Принято. Ждите.")],
 [("Give me your position.", "Укажи своё расположение."), ("Where should I report?", "Куда прибыть?")]),
'freedom': ([("No problem, I'll drop by.", "Без проблем, загляну."), ("Okay, man, I'm rolling.", "Окей, чувак, качу к тебе."), ("Cool, see you soon.", "Лады, скоро увидимся.")],
 [("Where are you hanging out?", "А ты где тусуешься?"), ("Drop me a point on the map, man.", "Кинь точку на карте, чувак.")]),
'csky': ([("All right, I'll find a safe path to you.", "Хорошо, найду к тебе безопасную тропу."), ("Understood, I'm coming.", "Понял, иду."), ("I'll be there if the Zone lets me.", "Буду, если Зона пропустит.")],
 [("How do I get to you?", "Как до тебя добраться?"), ("Mark your place on the map.", "Отметь место на карте.")]),
'ecolog': ([("Agreed, I'll come to you.", "Договорились, я к вам подойду."), ("Of course. I'll be there shortly.", "Разумеется. Скоро буду."), ("Reasonable. Expect me.", "Разумно. Ждите.")],
 [("Could you give me your coordinates?", "Не подскажете ваши координаты?"), ("Where exactly are you?", "Где именно вы находитесь?")]),
'killer': ([("Copy. I'm on my way.", "Принял. Выхожу."), ("Fine. Be alone.", "Хорошо. Будь один."), ("Understood. Out.", "Ясно. Конец связи.")],
 [("Meeting point?", "Место встречи?"), ("Coordinates.", "Координаты.")]),
'army': ([("Yes, sir. I'm coming.", "Так точно. Иду."), ("Roger, moving out.", "Вас понял, выдвигаюсь."), ("Understood. I'll be there.", "Есть. Скоро буду.")],
 [("Give me your square.", "Назови свой квадрат."), ("Where are you stationed?", "Где ты дислоцируешься?")]),
'bandit': ([("Okay, don't fuss, I'm coming.", "Лады, не кипишуй, иду."), ("Got you. I'll roll up soon.", "Понял, скоро подкачу."), ("Deal. Have the cash ready.", "Замётано. Бабки готовь.")],
 [("So where's your den?", "А хата твоя где?"), ("Where do I roll up to?", "Куда подгребать-то?")]),
'monolith': ([("I will come. The Monolith leads me.", "Я приду. Монолит ведёт меня."), ("So it shall be.", "Да будет так."), ("I hear and I go.", "Слышу и иду.")],
 [("Show me the way.", "Укажи мне путь."), ("Where do you serve?", "Где ты несёшь службу?")]),
'renegade': ([("Fine, I'm coming. No ambush.", "Ладно, иду. Только без засад."), ("Damn it. All right, wait.", "Вот же чёрт. Ладно, жди."), ("I'll come. Be ready to pay.", "Приду. Готовься платить.")],
 [("And where's your hole?", "И где твоя нора?"), ("Where are you hiding?", "Где ты прячешься?")]),
'greh': ([("The Zone will guide me to you.", "Зона приведёт меня к тебе."), ("I will walk this path.", "Я пройду этот путь."), ("Wait for me.", "Жди меня.")],
 [("Where does the path lead?", "Куда ведёт путь?"), ("Where shall I look for you?", "Где мне искать тебя?")]),
'isg': ([("Copy that. En route.", "Принял. В пути."), ("Affirmative, I'm moving.", "Подтверждаю, выдвигаюсь."), ("Understood. Out.", "Понял. Конец связи.")],
 [("Send me your coordinates.", "Передай координаты."), ("What is your position?", "Твоя позиция?")]),
}
rows = []
for f, (story, items) in NPC.items():
    for kind, lines in (('npc_story', story), ('npc_items', items)):
        assert len(lines) == 3
        rows += [(f'st_pdax_ct_{kind}_{f}_{i}', l) for i, l in enumerate(lines, 1)]
for f, (ok, where) in ME.items():
    assert len(ok) == 3 and len(where) == 2
    for kind, lines in (('me_ok', ok), ('me_where', where)):
        rows += [(f'st_pdax_ct_{kind}_{f}_{i}', l) for i, l in enumerate(lines, 1)]
for n, lang in enumerate(('eng', 'rus')):
    x = ['<?xml version="1.0" encoding="windows-1251"?>', '<!-- Written by tools/contacts/make_lines.py: edit the tables there -->', '<string_table>']
    for id_, l in rows:
        x += [f'\t<string id="{id_}">', f'\t\t<text>{escape(l[n])}</text>', '\t</string>']
    x += ['</string_table>', '']
    data = '\r\n'.join(x).encode('ascii' if lang == 'eng' else 'cp1251')
    open(os.path.join(OUT, lang, 'ui_st_pdax_contacts_lines.xml'), 'wb').write(data)
print(len(rows), 'lines per language')
