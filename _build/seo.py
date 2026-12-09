"""검색 노출용 마무리: 모든 실제 페이지에 네이버 인증·canonical·og 태그를 넣고 sitemap.xml, robots.txt를 만듭니다.
build.py → assemble_original.py 다음에 실행하세요."""
import os, re, datetime, json, html as H
import sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from guide_index import GUIDES

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = 'https://www.xn--2z1bn23ca.com'  # www.크크디.com
NAVER = 'd63fc5ee7f60a405eaddb23741e1efa4a17c0eda'
NAVER_WWW = '503e25edfbb27036139009b4fe75a148fa3dacf3'  # https://www.크크디.com (2026-12-09 등록)
OG_IMAGE = 'https://www.xn--2z1bn23ca.com/img/og.jpg'  # 아임웹 CDN에서 옮겨 온 사이트 자체 이미지
SKIP = {'_build', '.git'}
HOME_DESC = '사업장 정기 청소부터 입주 청소까지. 크크디에서 내 공간과 일정, 청소 조건에 맞는 전문 업체를 만나고 견적을 비교해보세요'
# 가이드 글마다 제목·설명을 따로 줘야 검색 결과에서 각각 노출돼요 (전부 같으면 중복으로 묶임)
META = {str(n): (f'{t} | 크크디 정기청소 가이드', d) for n, _, t, d in GUIDES}
META['26'] = ('사업장 정기청소 가이드 | 크크디', '정기청소 비용·견적 비교, 바닥 관리, 업체 고르는 기준까지. 사업장 정기청소 전에 알아두면 좋은 내용을 정리했어요.')
META['50'] = ('사업장 정기청소 무료 견적 비교 | 크크디', '사무실·상가·병원 등 사업장 정기청소, 조건만 남기면 검증된 업체 2곳의 견적을 무료로 비교해 드려요.')
META['blog'] = ('블로그 | 크크디', '청소업체 비교·선별 서비스 크크디의 청소 이야기와 실제 견적 사례를 전해드려요.')
LD_HOME = [
    {'@context': 'https://schema.org', '@type': 'WebSite', 'name': '크크디', 'alternateName': ['CrazyCleaningLady', '크크디랩'], 'url': BASE + '/'},
    {'@context': 'https://schema.org', '@type': 'Organization', 'name': '크크디', 'url': BASE + '/', 'logo': BASE + '/img/og.jpg',
     'description': HOME_DESC, 'sameAs': ['https://blog.naver.com/crazycleaner24', 'https://pf.kakao.com/_bxdDCn']},
]

def set_meta(h, title, desc):
    t, d = H.escape(title), H.escape(desc)
    h = re.sub(r'<title>[^<]*</title>', f'<title>{t}</title>', h, count=1)
    for pat, val in ((r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{d}">'),
                     (r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{t}">'),
                     (r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{d}">')):
        h = re.sub(pat, val, h, count=1) if re.search(pat, h) else h.replace('</head>', val + '</head>', 1)
    return h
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
    # 아임웹에서 복사돼 남은 관리자 스크립트(스팸가드 배너·BrandScope 등)는 쓰지 않으니 지워요.
    h = re.sub(r"\n;\n\n\(function\(\)\{\n// 이 조각은 자기 스코프.*?(?=</script>)", "\n", h, flags=re.S)
    if rel in META:
        h = set_meta(h, *META[rel])
    elif rel.startswith('blog/') and HOME_DESC in h:
        # 블로그 글은 본문 첫 문단으로 설명을 만들어요
        body = h.split('</head>', 1)[1]
        paras = [re.sub(r'\s+', ' ', H.unescape(re.sub(r'<[^>]+>', ' ', p))).strip() for p in re.findall(r'<p[^>]*>(.*?)</p>', body, re.S)]
        text = ' '.join(p for p in paras if len(p) > 15)
        if text:
            t = re.search(r'<title>([^<]*)</title>', h).group(1)
            h = set_meta(h, H.unescape(t).replace(' — 크크디 블로그', ' | 크크디'), text[:110].rstrip() + ('…' if len(text) > 110 else ''))
    h = re.sub(r'<script type="application/ld\+json">.*?</script>', '', h, flags=re.S)
    ld = LD_HOME if rel == '.' else []
    if rel in {str(g[0]) for g in GUIDES}:
        ld = [{'@context': 'https://schema.org', '@type': 'Article', 'headline': META[rel][0].split(' | ')[0], 'description': META[rel][1],
               'url': url, 'image': OG_IMAGE, 'author': {'@type': 'Organization', 'name': '크크디'}, 'publisher': {'@type': 'Organization', 'name': '크크디', 'logo': {'@type': 'ImageObject', 'url': OG_IMAGE}}}]
    h = re.sub(r'<link rel="canonical"[^>]*>|<meta name="naver-site-verification"[^>]*>|<meta property="og:(url|image|site_name)"[^>]*>|<meta name="robots"[^>]*>', '', h)
    tags = (f'<link rel="canonical" href="{url}"><meta name="naver-site-verification" content="{NAVER}"><meta name="naver-site-verification" content="{NAVER_WWW}">'
            f'<meta property="og:url" content="{url}"><meta property="og:site_name" content="크크디">'
            f'<meta property="og:image" content="{OG_IMAGE}">'
            + ''.join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in ld))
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
