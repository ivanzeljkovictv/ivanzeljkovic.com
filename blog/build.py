#!/usr/bin/env python3
"""Blog generator for ivanzeljkovic.com.

Pattern: one JSON file per post in blog/_src/ (slug, date, image, sr{title,excerpt,body}, en{...}, de{...}, ar{...}).
Run `python3 blog/build.py` from the repo root: it writes blog/index.html and blog/<slug>/index.html (Serbian),
plus en/, de/ and ar/ next to each, reusing the main page's styles, menu, language switch and scripts.
"""
import json, re, glob, os, html, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
main = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
LANGS = ('sr', 'en', 'de', 'ar')
EXTRA = '''
.bl-head{padding-top:30px;padding-bottom:30px}
.bl-head h1{font-size:clamp(44px,6vw,80px)}
.posts{display:grid;grid-template-columns:repeat(auto-fill,minmax(320px,1fr));gap:22px;padding-bottom:100px}
.post-card{display:flex;flex-direction:column;border-radius:22px;overflow:hidden;background:#0b0d12;border:1px solid #1c1f28;color:#F5F1E8;text-decoration:none;transition:transform .3s,border-color .3s}
.post-card:hover{transform:translateY(-4px);border-color:#E9B949;color:#F5F1E8}
.post-card img{width:100%;aspect-ratio:16/9;object-fit:cover;object-position:50% 25%;display:block}
.post-card .in{padding:22px 26px 28px}
.post-card h2{font-size:28px;margin:8px 0 10px}
.post-card p{margin:0;color:#D6D0C2;font-size:17px;line-height:1.5}
.date{font-weight:900;font-size:14px;letter-spacing:.18em;color:#E9B949}
.article{max-width:760px;margin:0 auto;padding:30px 22px 100px}
.article .cover{width:100%;aspect-ratio:16/9;object-fit:cover;object-position:50% 25%;border-radius:22px;display:block;margin:22px 0 34px}
.article h1{font-size:clamp(40px,5.4vw,64px);margin:14px 0 0;line-height:1.05}
.article h2{font-size:30px;margin:46px 0 14px}
.article p{font-size:20px;line-height:1.7;color:#D6D0C2;margin:0 0 18px}
.article p strong{color:#F5F1E8}
.article .lede{font-size:24px;color:#F5F1E8;font-weight:700;line-height:1.5}
.back{display:inline-block;margin-top:40px;font-weight:900}
@media (max-width:820px){header.wrap{position:relative}nav{display:flex!important;gap:16px;font-size:15px}.article p{font-size:18px}}
'''
# Everything the main page has in <head> from its first <style> on (styles, icons, manifest, lang.css)
HEAD = main[main.index('<style>'):main.index('</head>')].replace('</style>', EXTRA + '</style>', 1)
LANGJS = re.search(r'<script src="/lang/lang\.js[^>]*></script>', main).group(0)
LANG_MOBILE = re.search(r'<div class="lang lang-m".*?</div>', main, re.S).group(0)
LANG = re.search(r'<div class="lang" .*?</div>', main, re.S).group(0)
PROJECTS = re.search(r'<div class="dd">.*?</div></div>', main, re.S).group(0)
AFTER_NAV = main[main.index('<button class="burger"'):main.index('<section class="hero"')].rstrip()
BACK_TO_TOP = re.search(r'<div [^>]*><a class="totop".*?</a></div>', main, re.S).group(0)
CITIES = re.search(r'<footer.*?<div>(<span.*?)</div>\s*</footer>', main, re.S).group(1)

MONTHS = {'sr': ['januar','februar','mart','april','maj','jun','jul','avgust','septembar','oktobar','novembar','decembar'],
          'en': ['January','February','March','April','May','June','July','August','September','October','November','December'],
          'de': ['Januar','Februar','März','April','Mai','Juni','Juli','August','September','Oktober','November','Dezember'],
          'ar': ['يناير','فبراير','مارس','أبريل','مايو','يونيو','يوليو','أغسطس','سبتمبر','أكتوبر','نوفمبر','ديسمبر']}
LOCALE = {'sr': 'sr_RS', 'en': 'en_US', 'de': 'de_DE', 'ar': 'ar_AE'}
NAME = {'sr': 'Ivan Zeljković', 'en': 'Ivan Zeljković', 'de': 'Ivan Zeljković', 'ar': 'إيفان زيلكوفيتش'}
BLOG = {'sr': 'Blog', 'en': 'Blog', 'de': 'Blog', 'ar': 'المدوّنة'}
DESC = {'sr': 'Blog Ivana Zeljkovića: mediji, AI, kreativna strategija.',
        'en': "Ivan Zeljković's blog: media, AI and creative strategy.",
        'de': 'Der Blog von Ivan Zeljković: Medien, KI und Kreativstrategie.',
        'ar': 'مدوّنة إيفان زيلكوفيتش: الإعلام والذكاء الاصطناعي والاستراتيجية الإبداعية.'}

def sub(l):
    """URL folder of a language: Serbian is the root, the others have their own."""
    return '' if l == 'sr' else l + '/'

def fdate(d, l):
    d = datetime.date.fromisoformat(d)
    m = MONTHS[l][d.month-1]
    return {'sr': f'{d.day}. {m} {d.year}.', 'de': f'{d.day}. {m} {d.year}'}.get(l, f'{d.day} {m} {d.year}')

def ml(t, tag='span'):
    return ''.join(f'<{tag} data-lang="{l}">{t[l]}</{tag}>' for l in LANGS)

def words(sr, en, de, ar):
    return ml(dict(sr=sr, en=en, de=de, ar=ar))

def page(titles, desc, img, path, up, body, lang):
    esc = html.escape
    menu = re.sub(r'href="(?!https?:)', f'href="{up}', PROJECTS)
    alt = '\n'.join(f'<link rel="alternate" hreflang="{l}" href="https://ivanzeljkovic.com/{path}{sub(l)}">' for l in LANGS)
    tattr = ' '.join(f'data-title-{l}="{esc(titles[l])}"' for l in LANGS)
    force = '' if lang == 'sr' else f' data-force="{lang}"'
    return f'''<!doctype html>
<html lang="{lang}"{' dir="rtl"' if lang == 'ar' else ''} {tattr}>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(titles[lang])}</title>
<meta name="description" content="{esc(desc)}">
<meta property="og:title" content="{esc(titles[lang])}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:image" content="https://ivanzeljkovic.com/img/{img}">
<meta property="og:url" content="https://ivanzeljkovic.com/{path}{sub(lang)}">
<meta property="og:locale" content="{LOCALE[lang]}">
{alt}
{HEAD}</head>
<body class="lang-{lang}"{force}>{LANGJS}<header class="wrap" style="width:100%">
<a class="logo" href="{up}">IVAN ZELJKOVIĆ</a>
<div class="navr">
<nav>
{LANG_MOBILE}
<a href="{up}">{words('Početna', 'Home', 'Startseite', 'الرئيسية')}</a>
{menu}
<a href="{up}galerija/">{words('Galerija', 'Gallery', 'Galerie', 'المعرض')}</a>
<a href="{up}drustvene-mreze/">{words('Mreže', 'Social', 'Social', 'التواصل')}</a>
<a href="{up}blog/">{ml(BLOG)}</a>
</nav>
{LANG}
</div>
{AFTER_NAV}

{body}
{BACK_TO_TOP}
<footer class="wrap">
<div>© 2026 Ivan Zeljković · ivanzeljkovic.com</div>
<div class="fmail">hey@ivanzeljkovic.com</div><div>{CITIES}</div>
</footer>
</body>
</html>
'''

def write(path, text):
    d = os.path.join(ROOT, path)
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, 'index.html'), 'w', encoding='utf-8') as f:
        f.write(text)

posts = [json.load(open(f, encoding='utf-8')) for f in glob.glob(os.path.join(ROOT, 'blog/_src/*.json'))]
posts.sort(key=lambda p: p['date'], reverse=True)

def field(p, k):
    return {l: p[l][k] for l in LANGS}

def date(p):
    return ml({l: fdate(p['date'], l).upper() for l in LANGS})

for p in posts:
    path = f"blog/{p['slug']}/"
    for lang in LANGS:
        up = '../../' if lang == 'sr' else '../../../'
        body = f'''<article class="article">
<div class="date">{date(p)}</div>
<h1>{ml(field(p, 'title'))}</h1>
<img class="cover" src="{up}img/{p['image']}" alt="Ivan Zeljković">
{ml(field(p, 'body'), 'div')}
<a class="back" href="{up}blog/{sub(lang)}">{words('← Svi tekstovi', '← All posts', '← Alle Beiträge', '→ كل المقالات')}</a>
</article>'''
        titles = {l: f"{p[l]['title']} – {NAME[l]}" for l in LANGS}
        write(path + sub(lang), page(titles, p[lang]['excerpt'], p['image'], path, up, body, lang))

for lang in LANGS:
    up = '../' if lang == 'sr' else '../../'
    pre = '' if lang == 'sr' else '../'
    cards = ''.join(f'''<a class="post-card" href="{pre}{p['slug']}/{sub(lang)}"><img src="{up}img/{p['image']}" alt="" loading="lazy"><div class="in">
<div class="date">{date(p)}</div>
<h2>{ml(field(p, 'title'))}</h2>
<p>{ml(field(p, 'excerpt'))}</p></div></a>''' for p in posts)
    body = f'''<section class="bl-head wrap">
<div class="kicker">{words('BLOG', 'BLOG', 'BLOG', BLOG['ar'])}</div>
<h1>{words('Priče, ideje, iskustva', 'Stories, ideas, experience', 'Geschichten, Ideen, Erfahrungen', 'قصص وأفكار وتجارب')}</h1>
</section>
<section class="wrap"><div class="posts">{cards}</div></section>'''
    write('blog/' + sub(lang), page({l: f'{BLOG[l]} – {NAME[l]}' for l in LANGS}, DESC[lang],
          posts[0]['image'] if posts else 'ivan-milioner.jpg', 'blog/', up, body, lang))
print('built', len(posts), 'posts in', len(LANGS), 'languages')
