#!/usr/bin/env python3
"""Writes the song pages (English, Russian, German), their sitemap entries and the links to them
on the three artist pages. Run: python3 deploy/songs.py"""
import base64, io, json, pathlib, re
from PIL import Image, ImageEnhance, ImageFilter
ROOT = pathlib.Path(__file__).resolve().parent.parent / 'site'
URL, APPLE = 'https://sashadith.com', 'https://audio-ssl.itunes.apple.com/itunes-assets/AudioPreview'
DATE = '2027-01-01'  # last change of the texts
LANGS = ['en', 'ru', 'de']  # order of the switch at the top
PRE = {'en': '', 'ru': '/ru', 'de': '/de'}
UI = {
 'en': dict(name='English', loc='en_US', home='home', watch='Watch the video', get='Get the song', shops='Listen and buy', prev='30 second preview', play='Play preview', stop='Stop preview', more='More songs', all='All singles', singles='/#music',
   title='{} by Sasha Dith | Video, song, story', cover='Cover of {}', scene='Scene from the video {}', clip='official video', tales='The stories behind the songs',
   bh='Booking and press', bp='Booking, business, collaborations and press: your message goes straight to the office.', bb='Write a message', follow='Follow', cookie='Cookie settings'),
 'ru': dict(name='Русский', loc='ru_RU', home='на главную', watch='Смотреть клип', get='Слушать', shops='Слушать сингл', prev='Фрагмент 30 секунд', play='Включить фрагмент', stop='Остановить фрагмент', more='Другие песни', all='Все синглы', singles='/ru/#singles',
   title='{}, Sasha Dith | Клип, песня, история', cover='Обложка: {}', scene='Кадр из клипа {}', clip='официальный клип', tales='Истории песен',
   bh='Букинг и пресса', bp='Запросы по букингу, бизнесу, сотрудничеству и прессе приходят прямо в офис.', bb='Написать сообщение', follow='Соцсети', cookie='Настройки cookie'),
 'de': dict(name='Deutsch', loc='de_DE', home='zur Startseite', watch='Video ansehen', get='Song anhören', shops='Anhören und kaufen', prev='30 Sekunden Hörprobe', play='Hörprobe abspielen', stop='Hörprobe stoppen', more='Weitere Songs', all='Alle Singles', singles='/de/#singles',
   title='{} von Sasha Dith | Video, Song, Story', cover='Cover von {}', scene='Szene aus dem Video {}', clip='offizielles Video', tales='Die Geschichten der Songs',
   bh='Booking und Presse', bp='Anfragen für Booking, Business, Kooperationen und Presse gehen direkt an das Büro.', bb='Nachricht schreiben', follow='Folgen', cookie='Cookie-Einstellungen'),
}
# Shop: (name, key in a song's shops, address). Album ids come from his BandLink pages. KION Music has the Yandex ids.
# apple_ru: Apple sells the I Love Dance single only in Russia and a few neighbours, the remix album everywhere else.
SHOPS = {
 'spotify': ('Spotify', 'spotify', 'https://open.spotify.com/album/{}'), 'apple': ('Apple Music', 'apple', 'https://music.apple.com/album/{}'),
 'itunes': ('iTunes', 'apple', 'https://music.apple.com/album/{}?app=itunes'), 'deezer': ('Deezer', 'deezer', 'https://www.deezer.com/album/{}'),
 'yandex': ('Yandex Music', 'yandex', 'https://music.yandex.ru/album/{}'), 'vk': ('VK Music', 'vk', 'https://music.vk.com/link/{}'),
 'kion': ('KION Music', 'yandex', 'https://music.mts.ru/album/{}'), 'zvuk': ('Zvuk', 'zvuk', 'https://zvuk.com/release/{}'),
}
RU_FIRST = ['yandex', 'vk', 'kion', 'zvuk', 'spotify', 'apple', 'itunes', 'deezer']
SONGS = [
 dict(slug='ne-smogu-opyat-usnut', name='Не смогу опять уснуть', lang='ru', latin='Ne Smogu Opyat Usnut', year='2026', long=True,
  yt='i38e1_hhlIM', up='2026-12-18T06:34:33-08:00', sec=191, buy='j1qI7', shops=dict(spotify='0OYrODRoV4PgUmk1cNRjE3', apple='6844044444', yandex='45383535', vk='tdDKO'), cover='r_usnut2.jpg', still='s-usnut.jpg', clip='s-usnut.mp4', at='60% 30%', g=.63,
  p='211/v4/c9/82/66/c9826677-4316-1abb-d3d5-8a498e0f7312/mzaf_5191291996662609504.plus.aac.p.m4a',
  en=dict(role='The new single • 2026', h='One night, one message',
   desc='Не смогу опять уснуть (Ne Smogu Opyat Usnut), the 2026 single by Sasha Dith: watch the video around a rooftop set in Dubai, hear the song and read its story.',
   text=['She lies awake and waits for a single message. He is playing a set on a rooftop above Dubai at night. Between them are thousands of kilometres and one screen.',
    'The title means “I won’t be able to fall asleep again”. The song is tech house with a warm female voice, about the kind of night when you are waiting for just one word.',
    'Sasha Dith made and produced the track. Katrin sings it and plays the lead role in the video, which came out on 18 December 2026.'],
   by='Music and production: Sasha Dith. Vocals: Katrin.', marks=[]),
  ru=dict(role='Новый сингл • 2026', h='Одна ночь, одно сообщение',
   desc='«Не смогу опять уснуть», сингл Sasha Dith 2026 года: смотрите клип с сетом на крыше над ночным Дубаем, слушайте песню и читайте её историю.',
   text=['Она не спит и ждёт одно сообщение. Он играет сет на крыше над ночным Дубаем. Между ними тысячи километров и один экран.',
    'Это tech house с тёплым женским вокалом о ночи, когда ждёшь всего одно слово.',
    'Музыку написал и спродюсировал Sasha Dith. Поёт Катрин, она же сыграла главную роль в клипе. Премьера клипа состоялась 18 декабря 2026 года.'],
   by='Музыка и продакшн: Sasha Dith. Вокал: Катрин.', marks=[]),
  de=dict(role='Die neue Single • 2026', h='Eine Nacht, eine Nachricht',
   desc='Не смогу опять уснуть (Ne Smogu Opyat Usnut), die Single von Sasha Dith aus dem Jahr 2026: das Video mit dem Set über den Dächern von Dubai, Hörprobe und Story.',
   text=['Sie liegt wach und wartet auf eine einzige Nachricht. Er spielt nachts ein Set auf einem Dach über Dubai. Zwischen ihnen liegen Tausende Kilometer und ein Bildschirm.',
    'Der Titel bedeutet „Ich werde wieder nicht einschlafen können“. Der Song ist Tech House mit einer warmen Frauenstimme und handelt von einer Nacht, in der man auf ein einziges Wort wartet.',
    'Musik und Produktion stammen von Sasha Dith. Katrin singt den Song und spielt die Hauptrolle im Video, das am 18. Dezember 2026 erschienen ist.'],
   by='Musik und Produktion: Sasha Dith. Gesang: Katrin.', marks=[])),
 dict(slug='russian-girls', name='Russian Girls', lang='en', latin='', year='2005', long=False,
  yt='0TQPPGl-W8c', up='2012-03-27T02:37:30-07:00', sec=196, buy='jbbyJ', shops=dict(spotify='0f5EMjTvF0djc5gfvPRn0W', apple='1823883352', deezer='780779441', vk='vAP6V', zvuk='42311765'), cover='r_12.jpg', band='#f2a516;--on:#0b0507', still='v1.jpg', clip='h1.mp4', at='50% 20%', g=.65,
  p='125/v4/7c/78/c6/7c78c636-994b-4be9-6e9f-5c217bc0bc53/mzaf_16267367523124155782.plus.aac.p.m4a',
  en=dict(role='The debut single • 2005', h='The single that changed everything',
   desc='Russian Girls by Sasha Dith, 2005: the official video, a preview of the song and the story of the remake that took a Soviet pop line around the world.',
   text=['Russian Girls came out in 2005 and was Sasha Dith’s first big hit. The chorus quotes a line from the song of the same name by the group Kombinatsiya, and Vitaly Okorokov is credited as co-writer.',
    'The single went to number one in Russia, Poland and Turkey. In Germany it was released under licence by Universal Music, and in 2007 it spent eight weeks in the Swedish singles chart.',
    'The video was shot in one night in Slovenia, as the French magazine MAX reported in January 2006. On YouTube it passed 40 million views.',
    'In Turkey, as Sasha tells it, the minister of culture wanted the video banned for its revealing scenes. The music channels answered by putting it on double rotation, and the track played in resort hotels all over the country. Tours through Europe, Asia and America followed.'],
   by='Written by Sascha Dith and Vitaly Okorokov.', marks=[('40M+', 'views on YouTube'), ('No. 1', 'in Russia, Poland and Turkey'), ('8 weeks', 'in the Swedish singles chart, 2007')]),
  ru=dict(role='Дебютный сингл • 2005', h='Сингл, который изменил всё',
   desc='Russian Girls, дебютный сингл Sasha Dith 2005 года: официальный клип, фрагмент песни и история ремейка хита группы «Комбинация», который услышал весь мир.',
   text=['Russian Girls вышел в 2005 году и стал первым большим хитом Sasha Dith. В припеве звучит строчка из одноимённой песни группы «Комбинация», соавтором указан Виталий Окороков.',
    'Сингл стал номером один в России, Польше и Турции. В Германии он вышел по лицензии Universal Music, а в 2007 году восемь недель держался в шведском чарте синглов.',
    'Клип сняли за одну ночь в Словении, об этом в январе 2006 года писал французский журнал MAX. На YouTube он собрал больше 40 миллионов просмотров.',
    'В Турции, по рассказу Саши, министр культуры хотел запретить клип из-за откровенных сцен. В ответ музыкальные телеканалы поставили его в двойную ротацию, а трек звучал в курортных отелях по всей стране. После этого были туры по Европе, Азии и Америке.'],
   by='Авторы: Саша Дит и Виталий Окороков.', marks=[('40 млн+', 'просмотров на YouTube'), ('№ 1', 'в России, Польше и Турции'), ('8 недель', 'в шведском чарте синглов, 2007')]),
  de=dict(role='Die Debütsingle • 2005', h='Die Single, die alles veränderte',
   desc='Russian Girls von Sasha Dith, 2005: das offizielle Video, eine Hörprobe und die Geschichte des Remakes, das eine sowjetische Popzeile um die Welt brachte.',
   text=['Russian Girls erschien 2005 und war der erste große Hit von Sasha Dith. Im Refrain erklingt eine Zeile aus dem gleichnamigen Song der Gruppe Kombinazija, als Mitautor ist Vitaly Okorokov genannt.',
    'Die Single stieg in Russland, Polen und der Türkei auf Platz eins. In Deutschland erschien sie in Lizenz bei Universal Music, und 2007 stand sie acht Wochen in den schwedischen Singlecharts.',
    'Das Video entstand in einer einzigen Nacht in Slowenien, wie das französische Magazin MAX im Januar 2006 berichtete. Auf YouTube kam es auf über 40 Millionen Aufrufe.',
    'In der Türkei wollte der Kulturminister das Video wegen freizügiger Szenen verbieten, so erzählt es Sasha. Die Musiksender antworteten mit doppelter Rotation, und der Track lief in den Urlaubshotels im ganzen Land. Danach folgten Touren durch Europa, Asien und Amerika.'],
   by='Autoren: Sascha Dith und Vitaly Okorokov.', marks=[('40 Mio.+', 'Aufrufe auf YouTube'), ('Nr. 1', 'in Russland, Polen und der Türkei'), ('8 Wochen', 'in den schwedischen Singlecharts, 2007')])),
 dict(slug='i-love-dance', name='I Love Dance', lang='en', latin='', year='2010', long=False,
  yt='RvhyRdgbC7s', up='2012-03-28T03:21:36-07:00', sec=199, buy='iQ0cW', shops=dict(spotify='4Euk6NQwHGSdbOGUIkSj3e', apple='553420504', apple_ru='1886089229', deezer='940748551', yandex='41171616', vk='Zk4w2', zvuk='50230072'), cover='r_love2.jpg', band='#c4127a', still='v2.jpg', clip='h2.mp4', at='50% 20%', g=.71,
  p='115/v4/39/4c/cd/394ccdcd-15d2-bdf8-f9a1-50593a10cf6a/mzaf_9259613149965948929.plus.aac.p.m4a',
  en=dict(role='Single • 2010', h='Three words that stuck',
   desc='I Love Dance by Sasha Dith: the official video, a preview of the song and how a radio hit from 2009 turned three slightly wrong words into a slogan.',
   text=['Russian radio was already playing I Love Dance in the spring of 2009, long before the single was released in December 2010. German singer Janina recorded the vocals.',
    'The title is meant as “I love dance music”. In proper English the phrase sounds slightly wrong, but it stuck. A German label took it as its slogan and still uses it, and dance schools in the USA picked it as their name.',
    'In May 2009 the song reached number 19 in TopHit’s Russian radio chart and stayed on the list for at least 25 weeks. It also stood at the top of Europa Plus for more than half a year.'],
   by='Vocals: Janina.', marks=[('463,358', 'radio plays counted by TopHit'), ('No. 19', 'in the Russian radio chart, May 2009'), ('25 weeks', 'or more on that chart')]),
  ru=dict(role='Сингл • 2010', h='Три слова, которые прижились',
   desc='I Love Dance, сингл Sasha Dith: официальный клип, фрагмент песни и история радиохита 2009 года, название которого стало слоганом.',
   text=['Российские радиостанции играли I Love Dance уже весной 2009 года, задолго до выхода сингла в декабре 2010 года. Вокал записала немецкая певица Янина.',
    'Название значит примерно «I love dance music». По-английски фраза звучит не совсем правильно, но она прижилась: немецкий лейбл взял её как слоган и работает с ним до сих пор, а в США так назвали танцевальные школы.',
    'В мае 2009 года песня поднялась на 19-е место российского радиочарта TopHit и оставалась в нём не меньше 25 недель. Больше полугода она держалась и на вершине Europa Plus.'],
   by='Вокал: Янина.', marks=[('463 358', 'эфиров на радио по данным TopHit'), ('№ 19', 'в российском радиочарте, май 2009'), ('25 недель', 'или больше в этом чарте')]),
  de=dict(role='Single • 2010', h='Drei Worte, die blieben',
   desc='I Love Dance von Sasha Dith: das offizielle Video, eine Hörprobe und wie ein Radiohit von 2009 aus drei nicht ganz richtigen Worten einen Slogan machte.',
   text=['Im russischen Radio lief I Love Dance schon im Frühjahr 2009, lange bevor die Single im Dezember 2010 erschien. Den Gesang nahm die deutsche Sängerin Janina auf.',
    'Gemeint ist „I love dance music“. In korrektem Englisch klingt der Titel ein wenig falsch, aber er blieb hängen: Ein deutsches Label machte ihn zu seinem Slogan und nutzt ihn bis heute, und in den USA benannten sich Tanzschulen danach.',
    'Im Mai 2009 erreichte der Song Platz 19 der russischen Radiocharts von TopHit und blieb mindestens 25 Wochen auf der Liste. Auch bei Europa Plus stand er über ein halbes Jahr an der Spitze.'],
   by='Gesang: Janina.', marks=[('463.358', 'Radioeinsätze laut TopHit'), ('Nr. 19', 'der russischen Radiocharts, Mai 2009'), ('25 Wochen', 'oder länger in diesen Charts')])),
 dict(slug='ya-odna', name='Я одна', lang='ru', latin='Ya Odna', year='2010', long=False,
  yt='cD1O7M5oKps', up='2012-06-21T11:30:09-07:00', sec=231, buy='PO7Jl', shops=dict(spotify='2Zmh8zBWoXVimqrZbpm7wx', apple='494705345', deezer='508648261', yandex='398059', vk='eQXu'), cover='r_odnasf.jpg', band='#1b5285', still='v3.jpg', clip='h3.mp4', at='60% 30%', g=.74,
  p='221/v4/c1/fc/e2/c1fce26a-c18a-f486-72bb-3255050dffde/mzaf_1071420448163536103.plus.aac.p.m4a',
  en=dict(role='Blue Affair & Sasha Dith feat. Carlprit • 2010', h='A song that keeps coming back',
   desc='Я одна (Ya Odna) by Blue Affair & Sasha Dith feat. Carlprit: the official video, a preview of the song and the story of a hit that keeps coming back.',
   text=['Ya Odna means “I am alone”. The song is about a girl who is left on her own after a breakup, with Russian vocals by Nadya and an English rap by Carlprit.',
    'It is the second single Sasha Dith made with Blue Affair, after «Я буду с тобой». It came out in 2010 and travelled from Russia and Mexico to Thailand and Indonesia. The video has more than 13 million views on YouTube.',
    'Years later the song still turns up in the iTunes charts: number 10 in Slovakia in August 2021, number 11 in Armenia in August 2026. In 2024 Sasha released his own new version, the Sasha First Remix.'],
   by='Vocals: Nadya. Rap: Carlprit.', marks=[('13M+', 'views on YouTube'), ('No. 10', 'on iTunes in Slovakia, 2021'), ('No. 11', 'on iTunes in Armenia, 2026')]),
  ru=dict(role='Blue Affair & Sasha Dith feat. Carlprit • 2010', h='Песня, которая возвращается',
   desc='«Я одна», Blue Affair & Sasha Dith feat. Carlprit: официальный клип, фрагмент песни и история хита, который возвращается снова и снова.',
   text=['«Я одна» рассказывает о девушке, которая осталась одна после расставания. Русский вокал в куплетах и припеве исполнила Надя, английский рэп записал Carlprit.',
    'Это второй совместный сингл Sasha Dith и Blue Affair после «Я буду с тобой». Он вышел в 2010 году и разошёлся по всему миру: от России и Мексики до Таиланда и Индонезии. У клипа больше 13 миллионов просмотров на YouTube.',
    'Годы спустя песня всё ещё появляется в чартах iTunes: 10-е место в Словакии в августе 2021 года, 11-е место в Армении в августе 2026 года. В 2024 году Саша выпустил собственную новую версию, Sasha First Remix.'],
   by='Вокал: Надя. Рэп: Carlprit.', marks=[('13 млн+', 'просмотров на YouTube'), ('№ 10', 'в iTunes, Словакия, 2021'), ('№ 11', 'в iTunes, Армения, 2026')]),
  de=dict(role='Blue Affair & Sasha Dith feat. Carlprit • 2010', h='Ein Song, der immer wiederkommt',
   desc='Я одна (Ya Odna) von Blue Affair & Sasha Dith feat. Carlprit: das offizielle Video, eine Hörprobe und die Geschichte eines Hits, der immer wiederkommt.',
   text=['Ya Odna bedeutet „Ich bin allein“. Der Song handelt von einem Mädchen, das nach einer Trennung allein zurückbleibt. Den russischen Gesang übernahm Nadya, den englischen Rap Carlprit.',
    'Es ist die zweite gemeinsame Single von Sasha Dith und Blue Affair nach «Я буду с тобой». Sie erschien 2010 und ging um die Welt, von Russland und Mexiko bis nach Thailand und Indonesien. Das Video hat über 13 Millionen Aufrufe auf YouTube.',
    'Noch Jahre später taucht der Song in den iTunes-Charts auf: Platz 10 in der Slowakei im August 2021, Platz 11 in Armenien im August 2026. 2024 veröffentlichte Sasha seine eigene neue Version, den Sasha First Remix.'],
   by='Gesang: Nadya. Rap: Carlprit.', marks=[('13 Mio.+', 'Aufrufe auf YouTube'), ('Nr. 10', 'bei iTunes in der Slowakei, 2021'), ('Nr. 11', 'bei iTunes in Armenien, 2026')])),
 dict(slug='ya-budu-s-toboy', name='Я буду с тобой', lang='ru', latin='Ya Budu S Toboy', year='2007', long=False,
  yt='-WUdUHRnr7s', up='2012-03-28T11:48:14-07:00', sec=174, buy='bkHZF', shops=dict(spotify='61MBKXkpmwYsq3KPwCOYYo', apple='495470492', yandex='399713', vk='JjEPr'), cover='r_budu2.jpg', band='#0f6a80', still='v4.jpg', clip='h4.mp4', at='70% 25%', g=.75,
  p='221/v4/15/fb/30/15fb307a-935f-d9f8-a2a2-269ad88519f0/mzaf_1104472940923924543.plus.aac.p.m4a',
  en=dict(role='Blue Affair & Sasha Dith • 2007', h='The first song with Blue Affair',
   desc='Я буду с тобой (Ya Budu S Toboy) by Blue Affair & Sasha Dith, 2007: the official video, a preview and the story of a love song that is still in the charts.',
   text=['Ya Budu S Toboy means “I’ll be with you”. The love song came out in 2007 and was the first single Sasha Dith recorded with the project Blue Affair. Three years later they followed it with «Я одна».',
    'The video has almost 7 million views on YouTube. In 2013 Sasha returned to the song and recorded a new version with the singer Masha, and in 2020 the single was released again.',
    'It still has its listeners today. The release reached number 6 in the iTunes album chart in Estonia in October 2015, and in August 2026 the song was number 10 in Armenia.'],
   by='By Blue Affair and Sasha Dith.', marks=[('6.8M', 'views on YouTube'), ('No. 6', 'on iTunes in Estonia, 2015'), ('No. 10', 'on iTunes in Armenia, 2026')]),
  ru=dict(role='Blue Affair & Sasha Dith • 2007', h='Первая песня с Blue Affair',
   desc='«Я буду с тобой», Blue Affair & Sasha Dith, 2007: официальный клип, фрагмент песни и история трека о любви, который до сих пор попадает в чарты.',
   text=['Песня о любви «Я буду с тобой» вышла в 2007 году. Это первый сингл, который Sasha Dith записал вместе с проектом Blue Affair. Через три года за ним последовал «Я одна».',
    'У клипа почти 7 миллионов просмотров на YouTube. В 2013 году Саша вернулся к песне и записал новую версию с певицей Машей, а в 2020 году сингл переиздали.',
    'Песню слушают до сих пор. В октябре 2015 года релиз поднялся на 6-е место в чарте альбомов iTunes в Эстонии, а в августе 2026 года песня заняла 10-е место в Армении.'],
   by='Blue Affair и Sasha Dith.', marks=[('6,8 млн', 'просмотров на YouTube'), ('№ 6', 'в iTunes, Эстония, 2015'), ('№ 10', 'в iTunes, Армения, 2026')]),
  de=dict(role='Blue Affair & Sasha Dith • 2007', h='Der erste Song mit Blue Affair',
   desc='Я буду с тобой (Ya Budu S Toboy) von Blue Affair & Sasha Dith, 2007: das offizielle Video, eine Hörprobe und die Geschichte eines Liebeslieds.',
   text=['Ya Budu S Toboy bedeutet „Ich werde bei dir sein“. Das Liebeslied erschien 2007 und war die erste Single, die Sasha Dith mit dem Projekt Blue Affair aufnahm. Drei Jahre später folgte «Я одна».',
    'Das Video hat fast 7 Millionen Aufrufe auf YouTube. 2013 kehrte Sasha zu dem Song zurück und nahm eine neue Version mit der Sängerin Masha auf, 2020 wurde die Single neu veröffentlicht.',
    'Gehört wird der Song bis heute. Im Oktober 2015 erreichte die Veröffentlichung Platz 6 der iTunes-Albumcharts in Estland, im August 2026 stand der Song in Armenien auf Platz 10.'],
   by='Von Blue Affair und Sasha Dith.', marks=[('6,8 Mio.', 'Aufrufe auf YouTube'), ('Nr. 6', 'bei iTunes in Estland, 2015'), ('Nr. 10', 'bei iTunes in Armenien, 2026')])),
]
esc = lambda s: s.replace('&', '&amp;').replace('"', '&quot;')
path = lambda s, l: f"{PRE[l]}/songs/{s['slug']}/"
mark = lambda s, l: f' lang="{s["lang"]}"' if s['lang'] != l else ''
FOOT = re.search(r'<footer>.*?</footer>', (ROOT/'de/index.html').read_text(), re.S)[0]

def shops(s, l):
    return [(k, SHOPS[k][0], SHOPS[k][2].format(s['shops'].get(f'{SHOPS[k][1]}_{l}', s['shops'][SHOPS[k][1]]))) for k in (RU_FIRST if l == 'ru' else SHOPS) if SHOPS[k][1] in s['shops']]

def glow(s):
    """The cover as a small, strongly blurred picture: the light behind the artwork and the text."""
    im = Image.open(ROOT/'media'/s['cover']).convert('RGB').resize((96, 96), Image.LANCZOS).filter(ImageFilter.GaussianBlur(9))
    im = ImageEnhance.Color(im).enhance(1.5); top = max(hi for _, hi in im.getextrema())
    im = im.point(lambda v: min(255, int(v * 215 / top))); b = io.BytesIO(); im.save(b, 'WEBP', quality=82)
    return 'data:image/webp;base64,' + base64.b64encode(b.getvalue()).decode()

def page(s, l):
    u, t, url = UI[l], s[l], URL + path(s, l)
    full = s['name'] + (f" ({s['latin']})" if s['latin'] and l != 'ru' else '')
    title, me, cov = u['title'].format(full), {'@id': f'{URL}/#sasha'}, f"{URL}/media/{s['cover']}"
    if len(title) > 66: title = title.split(' |')[0]
    song = {'@id': f"{URL}{path(s, 'en')}#song"}
    graph = [
     {'@type': 'WebPage', '@id': url, 'url': url, 'name': title, 'description': t['desc'], 'inLanguage': l, 'dateModified': DATE, 'isPartOf': {'@id': f'{URL}/#website'}, 'mainEntity': song},
     {'@type': 'MusicRecording', **song, 'name': s['name'], **({'alternateName': s['latin']} if s['latin'] else {}), 'datePublished': s['year'], 'image': cov, 'byArtist': {'@type': ['Person', 'MusicGroup'], **me, 'name': 'Sasha Dith', 'url': f'{URL}/'}, 'url': url, 'sameAs': [f"https://band.link/{s['buy']}", f"https://www.youtube.com/watch?v={s['yt']}", *(a for k, _, a in shops(s, l) if k != 'itunes')]},
     {'@type': 'VideoObject', 'name': f"Sasha Dith, {s['name']} ({u['clip']})", 'description': t['text'][0], 'thumbnailUrl': f"{URL}/media/{s['still']}", 'uploadDate': s['up'], 'duration': f"PT{s['sec']//60}M{s['sec']%60}S", 'embedUrl': f"https://www.youtube.com/embed/{s['yt']}", 'about': song, 'creator': me},
     {'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': 1, 'name': 'Sasha Dith', 'item': f'{URL}{PRE[l]}/'}, {'@type': 'ListItem', 'position': 2, 'name': full, 'item': url}]}]
    alt = ''.join(f'<link rel="alternate" hreflang="{a}" href="{URL}{path(s, b)}">' for a, b in [*((x, x) for x in LANGS), ('x-default', 'en')])
    keys = ''.join(f'<a class="key{" lit" if x == l else ""}" href="{path(s, x)}" hreflang="{x}" lang="{x}"{" aria-current=page" if x == l else ""}><span>{UI[x]["name"]}</span></a>' for x in LANGS)
    marks = f'<section class="band" style="--c:{s["band"]}"><dl class="marks">' + ''.join(f'<div><dt>{b}</dt><dd>{a}</dd></div>' for a, b in t['marks']) + '</dl></section>\n' if t['marks'] else ''
    buy = ''.join(f'<a class="glass" target="_blank" rel="noopener" href="{a}"><svg aria-hidden="true"><use href="/media/shops.svg#{k}"/></svg><span>{n}</span></a>' for k, n, a in shops(s, l))
    more = ''.join(f'<li><a href="{path(o, l)}"><div class="m"><img src="/media/{o["still"]}" style="--at:{o["at"]}" alt="{u["scene"].format(o["name"])}" loading="lazy" width="960" height="540"></div><span{mark(o, l)}>{o["name"]}</span><small>{o["year"]}</small></a></li>' for o in SONGS if o is not s)
    foot = FOOT.replace('"Folgen"', f'"{u["follow"]}"').replace('Cookie-Einstellungen', u['cookie'])
    return f'''<!DOCTYPE html>
<html lang="{l}"><head><meta charset="utf-8"><title>{esc(title)}</title><meta name="viewport" content="width=device-width,initial-scale=1">
<!-- Made by deploy/songs.py, edit there -->
<meta name="description" content="{esc(t['desc'])}"><link rel="canonical" href="{url}">{alt}<link rel="icon" href="/favicon.ico?v=2" sizes="48x48"><link rel="icon" href="/icon-192.png?v=2" type="image/png" sizes="192x192"><link rel="apple-touch-icon" href="/apple-touch-icon.png?v=2"><meta name="theme-color" content="#050406">
<meta property="og:type" content="music.song"><meta property="og:site_name" content="Sasha Dith"><meta property="og:locale" content="{u['loc']}"><meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(t['desc'])}"><meta property="og:url" content="{url}"><meta property="og:image" content="{cov}"><meta name="twitter:card" content="summary">
<script type="application/ld+json">{json.dumps({'@context': 'https://schema.org', '@graph': graph}, ensure_ascii=False)}</script>
<link rel="preload" href="/fonts/sofia-sans-extra-condensed-{'cyrillic' if s['lang'] == 'ru' else 'latin'}-900-italic.woff2" as="font" type="font/woff2" crossorigin><link rel="stylesheet" href="/fonts.css"><link rel="stylesheet" href="/buttons.css"><link rel="stylesheet" href="/lang.css"><link rel="stylesheet" href="/song.css"></head><body>
<header><a class="logo" href="/"><img src="/media/logo_w.png" alt="Sasha Dith, {u['home']}" width="170" height="107"></a><nav class="keys" aria-label="Language">{keys}</nav></header>
<main><section class="hero{' long' if s['long'] else ''}"><div class="clip" style="--at:{s['at']}"><img src="/media/{s['still']}" alt="" fetchpriority="high"><video src="/media/{s['clip']}" poster="/media/{s['still']}" muted loop playsinline preload="metadata" aria-hidden="true"></video></div>
<h1{mark(s, l)}>{s['name']}</h1><p class="role">{esc(t['role'])}</p>
<div class="keys"><a target="_blank" rel="noopener" class="key lit" href="https://www.youtube.com/watch?v={s['yt']}"><span>{u['watch']}</span></a><a target="_blank" rel="noopener" class="key" href="https://band.link/{s['buy']}"><span>{u['get']}</span></a></div></section>
<section class="story"><div class="glow" aria-hidden="true"><img src="{glow(s)}" alt=""></div><div class="disc"><img src="/media/{s['cover']}" alt="{esc(u['cover'].format(full))}" width="600" height="600"><div class="deck"><button id="pv" type="button" aria-label="{u['play']}" data-stop="{u['stop']}" data-g="{s['g']}" data-p="{APPLE}{s['p']}"><i></i><i></i></button><div class="tx"><span>{u['prev']}</span><div class="bar"></div></div></div></div>
<div class="words"><h2>{t['h']}</h2>{''.join(f'<p>{x}</p>' for x in t['text'])}<p class="by">{t['by']}</p>
<nav class="shops" aria-labelledby="shops"><h3 id="shops">{u['shops']}</h3>{buy}</nav></div></section>
{marks}<section class="more"><h2>{u['more']}</h2><ul>{more}</ul><div class="keys"><a class="key" href="{u['singles']}"><span>{u['all']}</span></a></div></section>
<section class="red"><h2>{u['bh']}</h2><p>{u['bp']}</p><a class="go dk" href="/#booking"><span>{u['bb']}</span></a></section></main>
{foot}
<script src="/song.js" defer></script><script src="/glass.js" defer></script><script src="/consent.js" defer></script></body></html>
'''

def put(file, pattern, new, **kw):
    f = ROOT/file; old = f.read_text(); text, n = re.subn(pattern, lambda m: new, old, count=1, **kw)
    assert n == 1, (file, pattern); f.write_text(text)

for s in SONGS:
    for l in LANGS:
        d = ROOT/path(s, l).strip('/'); d.mkdir(parents=True, exist_ok=True); (d/'index.html').write_text(page(s, l))
rows = ''.join(f"<url><loc>{URL}{path(s, l)}</loc><lastmod>{DATE}</lastmod>" + ''.join(f'<xhtml:link rel="alternate" hreflang="{a}" href="{URL}{path(s, b)}"/>' for a, b in [*((x, x) for x in LANGS), ('x-default', 'en')]) + '</url>\n' for s in SONGS for l in LANGS)
put('sitemap.xml', r'(<url><loc>[^<]*/songs/.*?</url>\n)*</urlset>', rows + '</urlset>')
for l in LANGS:
    rows = ''.join(f'<a href="{path(s, l)}"><b{mark(s, l)}>{s["name"]}</b><span>{s[l]["h"]}</span></a>' for s in SONGS)
    faces = ''.join(f'<div class="face{" on" if s is SONGS[0] else ""}"><img class="v" src="{glow(s)}" alt=""><img class="c" src="/media/{s["cover"]}" alt="" loading="lazy" width="600" height="600"></div>' for s in SONGS)
    put((PRE[l] + '/index.html').lstrip('/'), r'<nav class="tales".*?</nav>', f'<nav class="tales" aria-labelledby="tales"><h2 id="tales">{UI[l]["tales"]}</h2><div class="lp" aria-hidden="true"><div class="turn">{faces}</div><div class="shine"></div></div>{rows}</nav>')
