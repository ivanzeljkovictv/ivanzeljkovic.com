#!/usr/bin/env python3
"""Blog generator for ivanzeljkovic.com.

Pattern: one JSON file per post in blog/_src/ (slug, date, image, sr{title,excerpt,body}, en{...}).
Run `python3 blog/build.py` from the repo root: it writes blog/index.html and blog/<slug>/index.html,
reusing the main site's styles, header and SR/EN switch.
"""
import json, re, glob, os, html, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
main = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
STYLE = re.search(r'<style>.*?</style>', main, re.S).group(0)
SCRIPT = re.search(r'<script>.*?</script>', main, re.S).group(0)
ICON = re.search(r']*>', main).group(0)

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
STYLE = STYLE.replace('</style>', EXTRA + '</style>')

FORCE_EN = "<script>try{localStorage.setItem('lang','en')}catch(e){}</script>"

MONTHS = {'sr': ['januar','februar','mart','april','maj','jun','jul','avgust','septembar','oktobar','novembar','decembar'],
          'en': ['January','February','March','April','May','June','July','August','September','October','November','December']}

def fdate(d, l):
    d = datetime.date.fromisoformat(d)
    return f"{d.day}. {MONTHS['sr'][d.month-1]} {d.year}." if l == 'sr' else f"{d.day} {MONTHS['en'][d.month-1]} {d.year}"

def both(sr, en, tag='span'):
    return f'<{tag} data-lang="sr">{sr}</{tag}><{tag} data-lang="en">{en}</{tag}>'

def page(title, desc, img, url, up, body, lang='sr', alt=None):
    return f'''<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:image" content="https://ivanzeljkovic.com/img/{img}">
<meta property="og:url" content="https://ivanzeljkovic.com/{url}">
<meta property="og:locale" content="{'en_US' if lang=='en' else 'sr_RS'}">
{alt or ''}
{ICON}
{STYLE}
<link rel="icon" type="image/png" sizes="48x48" href="/icons/ivan-48.png">
<link rel="apple-touch-icon" href="/icons/ivan-apple-touch.png">
<link rel="manifest" href="/manifest.webmanifest">
<meta name="theme-color" content="#050608">
</head>
<body class="lang-{lang}">
{FORCE_EN if lang=='en' else ''}
<header class="wrap" style="width:100%">
<a class="logo" href="{up}">IVAN ZELJKOVIĆ</a>
<div class="navr">
<nav>
<a href="{up}">{both('Početna','Home')}</a>
<div class="dd"><a href="{up}#projekti"><span data-lang="sr">Projekti</span><span data-lang="en">Projects</span> ▾</a><div class="menu"><a href="https://olympus-stack.com" target="_blank" rel="noopener">Olympus Stack</a><a href="https://evansmedia.net" target="_blank" rel="noopener">Evans Media Group</a><a href="https://poddster.com" target="_blank" rel="noopener">Poddster &amp; PodClub</a><a href="https://dubai.nasbiro.com" target="_blank" rel="noopener">Naš Biro</a><a href="https://mojazzm.com" target="_blank" rel="noopener"><span data-lang="sr">Zona zdravlja i mršavljenja</span><span data-lang="en">Health and Weight Loss Zone</span></a><a href="{up}kviz/">Quizstorming</a><a href="{up}humans-in-the-ai-loop/">Humans in the AI Loop</a><a href="https://thesandclubpodcast.com" target="_blank" rel="noopener">The Sand Club Podcast</a></div></div>
<a href="{up}galerija/">{both('Galerija','Gallery')}</a>
<a href="{up}blog/">Blog</a>
</nav>
<div class="lang" role="group" aria-label="Jezik / Language">
<button type="button" data-set="sr" class="on">SR</button>
<button type="button" data-set="en">EN</button>
</div>
</div>
<button class="burger" type="button" aria-label="Meni / Menu" aria-expanded="false" onclick="var h=this.closest('header');h.classList.toggle('open');this.setAttribute('aria-expanded',h.classList.contains('open'))"><i></i><i></i><i></i></button>
<script>document.querySelectorAll('header nav a').forEach(function(a){{a.addEventListener('click',function(){{var h=a.closest('header');if(!a.parentNode.classList.contains('dd'))h.classList.remove('open')}})}})</script>
</header>
{body}
<div style="text-align:center;padding:30px 0 10px"><a class="totop" href="#" onclick="window.scrollTo({{top:0,behavior:'smooth'}});return false" style="display:inline-flex;align-items:center;gap:6px;padding:10px 20px;border-radius:999px;border:2px solid #F5B700;color:#F5B700;font-weight:800;text-decoration:none">↑ <span data-lang="sr">Na vrh</span><span data-lang="en">Back to top</span></a></div>
<footer class="wrap">
<div>© 2026 Ivan Zeljković · ivanzeljkovic.com</div>
<div>Dubai · Beograd</div>
</footer>
{SCRIPT}
</body>
</html>
'''

posts = [json.load(open(f, encoding='utf-8')) for f in glob.glob(os.path.join(ROOT, 'blog/_src/*.json'))]
posts.sort(key=lambda p: p['date'], reverse=True)

def hreflang(path):
    u='https://ivanzeljkovic.com/'+path
    return f'<link rel="alternate" hreflang="sr" href="{u}">\n<link rel="alternate" hreflang="en" href="{u}en/">'

for p in posts:
    sr, en = p['sr'], p['en']
    for lang in ('sr', 'en'):
        up = '../../' if lang == 'sr' else '../../../'
        body = f'''<article class="article">
<div class="date">{both(fdate(p['date'],'sr').upper(), fdate(p['date'],'en').upper())}</div>
<h1>{both(sr['title'], en['title'])}</h1>
<img class="cover" src="{up}img/{p['image']}" alt="Ivan Zeljković">
<div data-lang="sr">{sr['body']}</div>
<div data-lang="en">{en['body']}</div>
<a class="back" href="{up}blog/{'' if lang=='sr' else 'en/'}">{both('← Svi tekstovi','← All posts')}</a>
</article>'''
        d = os.path.join(ROOT, 'blog', p['slug'], '' if lang == 'sr' else 'en')
        os.makedirs(d, exist_ok=True)
        t = p[lang]
        open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(
            page(f"{t['title']} – Ivan Zeljković", t['excerpt'], p['image'],
                 f"blog/{p['slug']}/" + ('' if lang == 'sr' else 'en/'), up, body, lang, hreflang(f"blog/{p['slug']}/")))

for lang in ('sr', 'en'):
    up = '../' if lang == 'sr' else '../../'
    pre = '' if lang == 'sr' else '../'
    cards = ''.join(f'''<a class="post-card" href="{pre}{p['slug']}/{'' if lang=='sr' else 'en/'}"><img src="{up}img/{p['image']}" alt="" loading="lazy"><div class="in">
<div class="date">{both(fdate(p['date'],'sr').upper(), fdate(p['date'],'en').upper())}</div>
<h2>{both(p['sr']['title'], p['en']['title'])}</h2>
<p>{both(p['sr']['excerpt'], p['en']['excerpt'])}</p></div></a>''' for p in posts)
    index_body = f'''<section class="bl-head wrap">
<div class="kicker">BLOG</div>
<h1>{both('Priče, ideje, iskustva','Stories, ideas, experience')}</h1>
</section>
<section class="wrap"><div class="posts">{cards}</div></section>'''
    d = os.path.join(ROOT, 'blog', '' if lang == 'sr' else 'en')
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(
        page('Blog – Ivan Zeljković', 'Blog Ivana Zeljkovića: mediji, AI, kreativna strategija.' if lang == 'sr' else "Ivan Zeljković's blog: media, AI and creative strategy.",
             posts[0]['image'] if posts else 'ivan-milioner.jpg', 'blog/' + ('' if lang == 'sr' else 'en/'), up, index_body, lang, hreflang('blog/')))
print('built', len(posts), 'posts')
