"""검색 노출용 마무리: 모든 실제 페이지에 네이버 인증·canonical·og 태그를 넣고 sitemap.xml, robots.txt를 만듭니다.
build.py → assemble_original.py 다음에 실행하세요."""
import os, re, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = 'https://www.xn--2z1bn23ca.com'  # www.크크디.com
NAVER = 'd63fc5ee7f60a405eaddb23741e1efa4a17c0eda'
NAVER_WWW = '503e25edfbb27036139009b4fe75a148fa3dacf3'  # https://www.크크디.com (2026-12-09 등록)
OG_IMAGE = 'https://cdn.imweb.me/upload/S2024122381d606ff7679b/c3bbc6929b92b.png'  # 아임웹 해지 전 사이트로 옮겨야 함
SKIP = {'_build', '.git'}
NOINDEX = {'56'}  # 입주청소는 광고 전까지 검색 제외

pages = []
for d, dirs, files in os.walk(ROOT):
    dirs[:] = [x for x in dirs if x not in SKIP]
    if 'index.html' not in files:
        continue
    p = os.path.join(d, 'index.html')
    h = open(p, encoding='utf-8').read()
    if 'http-equiv="refresh"' in h:
        continue
    rel = os.path.relpath(d, ROOT).replace(os.sep, '/')
    path = '/' if rel == '.' else '/' + rel + '/'
    url = BASE + path
    h = re.sub(r'<link rel="canonical"[^>]*>|<meta name="naver-site-verification"[^>]*>|<meta property="og:(url|image|site_name)"[^>]*>|<meta name="robots"[^>]*>', '', h)
    tags = (f'<link rel="canonical" href="{url}"><meta name="naver-site-verification" content="{NAVER}"><meta name="naver-site-verification" content="{NAVER_WWW}">'
            f'<meta property="og:url" content="{url}"><meta property="og:site_name" content="크크디">'
            f'<meta property="og:image" content="{OG_IMAGE}">')
    if rel in NOINDEX:
        tags += '<meta name="robots" content="noindex">'
    else:
        pages.append(path)
    h = h.replace('</head>', tags + '</head>', 1)
    open(p, 'w', encoding='utf-8').write(h)

today = datetime.date.today().isoformat()
order = lambda x: (x != '/', not x.startswith('/26'), not x.startswith('/blog'), x)
with open(os.path.join(ROOT, 'sitemap.xml'), 'w', encoding='utf-8') as f:
    f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n')
    for x in sorted(pages, key=order):
        f.write(f'  <url><loc>{BASE}{x}</loc><lastmod>{today}</lastmod></url>\n')
    f.write('</urlset>\n')
with open(os.path.join(ROOT, 'robots.txt'), 'w', encoding='utf-8') as f:
    f.write(f'User-agent: *\nAllow: /\n\nSitemap: {BASE}/sitemap.xml\n')
print(len(pages), 'pages in sitemap')
