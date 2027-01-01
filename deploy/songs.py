#!/usr/bin/env python3
"""Writes the song pages site/songs/<slug>/index.html. Run: python3 deploy/songs.py
DRAFT=True keeps them out of search engines (noindex, not linked, not in the sitemap)."""
import json, pathlib, re
DRAFT = True
ROOT = pathlib.Path(__file__).resolve().parent.parent / 'site'
URL = 'https://sashadith.com'
APPLE = 'https://audio-ssl.itunes.apple.com/itunes-assets/'
SONGS = [
 dict(slug='ne-smogu-opyat-usnut', name='Не смогу опять уснуть', lang='ru', latin='Ne Smogu Opyat Usnut', year='2026', role='The new single, 2026', long=True,
  yt='i38e1_hhlIM', up='2026-12-18T06:34:33-08:00', sec=191, buy='j1qI7', cover='r_usnut2.jpg', still='s-usnut.jpg', clip='s-usnut.mp4', at='60% 30%', g=.63,
  p='AudioPreview211/v4/c9/82/66/c9826677-4316-1abb-d3d5-8a498e0f7312/mzaf_5191291996662609504.plus.aac.p.m4a',
  desc='Не смогу опять уснуть (Ne Smogu Opyat Usnut), the 2026 single by Sasha Dith: watch the video shot around a rooftop set in Dubai, hear the song and read its story.',
  h='One night, one message',
  text=['She lies awake and waits for a single message. He is playing a set on a rooftop above Dubai at night. Between them are thousands of kilometres and one screen.',
   'The title means “I won’t be able to fall asleep again”. The song is tech house with a warm female voice, about the kind of night when you are waiting for just one word.',
   'Sasha Dith made and produced the track. Katrin sings it and plays the lead role in the video, which came out on 18 December 2026.'],
  by='Music and production: Sasha Dith. Vocals: Katrin.', marks=[]),
 dict(slug='russian-girls', name='Russian Girls', lang='en', latin='', year='2005', role='The debut single, 2005', long=False,
  yt='0TQPPGl-W8c', up='2012-03-27T02:37:30-07:00', sec=196, buy='jbbyJ', cover='r_12.jpg', still='v1.jpg', clip='h1.mp4', at='50% 20%', g=.65,
  p='AudioPreview125/v4/7c/78/c6/7c78c636-994b-4be9-6e9f-5c217bc0bc53/mzaf_16267367523124155782.plus.aac.p.m4a',
  desc='Russian Girls by Sasha Dith, 2005: the official video, a preview of the song and the story of the remake that took a Soviet pop line around the world.',
  h='The single that changed everything',
  text=['Russian Girls came out in 2005 and was Sasha Dith’s first big hit. The chorus quotes a line from the song of the same name by the group Kombinatsiya, and Vitaly Okorokov is credited as co-writer.',
   'The single went to number one in Russia, Poland and Turkey. In Germany it was released under licence by Universal Music, and in 2007 it spent eight weeks in the Swedish singles chart.',
   'The video was shot in one night in Slovenia, as the French magazine MAX reported in January 2006. On YouTube it passed 40 million views.',
   'In Turkey, as Sasha tells it, the minister of culture wanted the video banned for its revealing scenes. The music channels answered by putting it on double rotation, and the track played in resort hotels all over the country. Tours through Europe, Asia and America followed.'],
  by='Written by Sascha Dith and Vitaly Okorokov.',
  marks=[('40M+','views on YouTube'),('No. 1','in Russia, Poland and Turkey'),('8 weeks','in the Swedish singles chart, 2007')]),
 dict(slug='i-love-dance', name='I Love Dance', lang='en', latin='', year='2010', role='Single, 2010', long=False,
  yt='RvhyRdgbC7s', up='2012-03-28T03:21:36-07:00', sec=199, buy='iQ0cW', cover='r_love2.jpg', still='v2.jpg', clip='h2.mp4', at='50% 20%', g=.71,
  p='AudioPreview115/v4/39/4c/cd/394ccdcd-15d2-bdf8-f9a1-50593a10cf6a/mzaf_9259613149965948929.plus.aac.p.m4a',
  desc='I Love Dance by Sasha Dith: the official video, a preview of the song and how a radio hit from 2009 turned three slightly wrong words into a slogan.',
  h='Three words that stuck',
  text=['Russian radio was already playing I Love Dance in the spring of 2009, long before the single was released in December 2010. German singer Janina recorded the vocals.',
   'The title is meant as “I love dance music”. In proper English the phrase sounds slightly wrong, but it stuck. A German label took it as its slogan and still uses it, and dance schools in the USA picked it as their name.',
   'In May 2009 the song reached number 19 in TopHit’s Russian radio chart and stayed on the list for at least 25 weeks. It also stood at the top of Europa Plus for more than half a year.'],
  by='Vocals: Janina.',
  marks=[('463,358','radio plays counted by TopHit'),('No. 19','in the Russian radio chart, May 2009'),('25 weeks','or more on that chart')]),
 dict(slug='ya-odna', name='Я одна', lang='ru', latin='Ya Odna', year='2010', role='Blue Affair & Sasha Dith feat. Carlprit, 2010', long=False,
  yt='cD1O7M5oKps', up='2012-06-21T11:30:09-07:00', sec=231, buy='PO7Jl', cover='r_odnasf.jpg', still='v3.jpg', clip='h3.mp4', at='60% 30%', g=.74,
  p='AudioPreview221/v4/c1/fc/e2/c1fce26a-c18a-f486-72bb-3255050dffde/mzaf_1071420448163536103.plus.aac.p.m4a',
  desc='Я одна (Ya Odna) by Blue Affair & Sasha Dith feat. Carlprit: the official video, a preview of the song and the story of a hit that keeps coming back.',
  h='A song that keeps coming back',
  text=['Ya Odna means “I am alone”. The song is about a girl who is left on her own after a breakup, with Russian vocals by Nadya and an English rap by Carlprit.',
   'It is the second single Sasha Dith made with Blue Affair, after «Я буду с тобой». It came out in 2010 and travelled from Russia and Mexico to Thailand and Indonesia. The video has more than 13 million views on YouTube.',
   'Years later the song still turns up in the iTunes charts: number 10 in Slovakia in August 2021, number 11 in Armenia in August 2026. In 2024 Sasha released his own new version, the Sasha First Remix.'],
  by='Vocals: Nadya. Rap: Carlprit.',
  marks=[('13M+','views on YouTube'),('No. 10','on iTunes in Slovakia, 2021'),('No. 11','on iTunes in Armenia, 2026')]),
]
esc = lambda s: s.replace('&', '&amp;').replace('"', '&quot;')
foot = re.search(r'<footer>.*?</footer>', (ROOT/'de/index.html').read_text(), re.S)[0].replace('aria-label="Folgen"', 'aria-label="Follow"').replace('Cookie-Einstellungen', 'Cookie settings')

def page(s):
    url, L = f"{URL}/songs/{s['slug']}/", f' lang="{s["lang"]}"' if s['lang'] != 'en' else ''
    full = s['name'] + (f" ({s['latin']})" if s['latin'] else '')
    title = f"{full} by Sasha Dith | Video, song, story"
    me, cov = {'@id': f'{URL}/#sasha'}, f"{URL}/media/{s['cover']}"
    graph = [
     {'@type': 'WebPage', '@id': url, 'url': url, 'name': title, 'description': s['desc'], 'inLanguage': 'en', 'isPartOf': {'@id': f'{URL}/#website'}, 'mainEntity': {'@id': url+'#song'}},
     {'@type': 'MusicRecording', '@id': url+'#song', 'name': s['name'], **({'alternateName': s['latin']} if s['latin'] else {}), 'datePublished': s['year'], 'image': cov, 'byArtist': {'@type': ['Person', 'MusicGroup'], '@id': f'{URL}/#sasha', 'name': 'Sasha Dith', 'url': f'{URL}/'}, 'url': url, 'sameAs': [f"https://band.link/{s['buy']}", f"https://www.youtube.com/watch?v={s['yt']}"]},
     {'@type': 'VideoObject', 'name': f"Sasha Dith, {s['name']} (official video)", 'description': s['text'][0], 'thumbnailUrl': f"{URL}/media/{s['still']}", 'uploadDate': s['up'], 'duration': f"PT{s['sec']//60}M{s['sec']%60}S", 'embedUrl': f"https://www.youtube.com/embed/{s['yt']}", 'about': {'@id': url+'#song'}, 'creator': me},
     {'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': 1, 'name': 'Sasha Dith', 'item': f'{URL}/'}, {'@type': 'ListItem', 'position': 2, 'name': full, 'item': url}]}]
    marks = '<section class="marks-wrap"><dl class="marks">' + ''.join(f'<div><dt>{b}</dt><dd>{a}</dd></div>' for a, b in s['marks']) + '</dl></section>\n' if s['marks'] else ''
    more = ''.join(f'<li><a href="/songs/{o["slug"]}/"><div class="m"><img src="/media/{o["still"]}" alt="Scene from the video {o["name"]}" loading="lazy" width="960" height="540"></div><span{" lang=ru" if o["lang"]=="ru" else ""}>{o["name"]}</span><small>{o["year"]}</small></a></li>' for o in SONGS if o is not s)
    return f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>{esc(title)}</title><meta name="viewport" content="width=device-width,initial-scale=1">
<!-- Made by deploy/songs.py, edit there -->
{'<meta name="robots" content="noindex">' if DRAFT else ''}<meta name="description" content="{esc(s['desc'])}"><link rel="canonical" href="{url}"><link rel="icon" href="/favicon.ico?v=2" sizes="48x48"><link rel="icon" href="/icon-192.png?v=2" type="image/png" sizes="192x192"><link rel="apple-touch-icon" href="/apple-touch-icon.png?v=2"><meta name="theme-color" content="#050406">
<meta property="og:type" content="music.song"><meta property="og:site_name" content="Sasha Dith"><meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(s['desc'])}"><meta property="og:url" content="{url}"><meta property="og:image" content="{cov}"><meta name="twitter:card" content="summary">
<script type="application/ld+json">{json.dumps({'@context': 'https://schema.org', '@graph': graph}, ensure_ascii=False)}</script>
<link rel="preload" href="/fonts/sofia-sans-extra-condensed-{'cyrillic' if s['lang']=='ru' else 'latin'}-900-italic.woff2" as="font" type="font/woff2" crossorigin><link rel="stylesheet" href="/fonts.css"><link rel="stylesheet" href="/buttons.css"><link rel="stylesheet" href="/lang.css"><link rel="stylesheet" href="/song.css"></head><body>
<header><a class="logo" href="/"><img src="/media/logo_w.png" alt="Sasha Dith, home" width="170" height="107"></a><nav class="keys" aria-label="Main"><a class="key" href="/#music"><span>All singles</span></a></nav></header>
<main><section class="hero{' long' if s['long'] else ''}"><div class="clip" style="--at:{s['at']}"><img src="/media/{s['still']}" alt="" fetchpriority="high"><video src="/media/{s['clip']}" poster="/media/{s['still']}" muted loop playsinline preload="metadata" aria-hidden="true"></video></div>
<h1{L}>{s['name']}</h1><p class="role">{esc(s['role'])}</p>
<div class="keys"><a target="_blank" rel="noopener" class="key lit" href="https://www.youtube.com/watch?v={s['yt']}"><span>Watch the video</span></a><a target="_blank" rel="noopener" class="key" href="https://band.link/{s['buy']}"><span>Get the song</span></a></div></section>
<section class="story"><div class="disc"><img src="/media/{s['cover']}" alt="Cover of {esc(full)}" width="600" height="600"><div class="deck"><button id="pv" type="button" aria-label="Play preview" data-g="{s['g']}" data-p="{APPLE}{s['p']}"><i></i><i></i></button><div class="tx"><span>30 second preview</span><div class="bar"></div></div></div></div>
<div class="words"><h2>{s['h']}</h2>{''.join(f'<p>{t}</p>' for t in s['text'])}<p class="by">{s['by']}</p></div></section>
{marks}<section class="more"><h2>More songs</h2><ul>{more}</ul></section>
<section class="red"><h2>Booking and press</h2><p>Booking, business, collaborations and press: your message goes straight to the office.</p><a class="go" href="/#booking">Write a message</a></section></main>
{foot}
<script src="/song.js" defer></script><script src="/consent.js" defer></script></body></html>
'''
for s in SONGS:
    d = ROOT/'songs'/s['slug']; d.mkdir(parents=True, exist_ok=True); (d/'index.html').write_text(page(s))
    print(d)
