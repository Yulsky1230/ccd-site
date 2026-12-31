"""이미 있는 글 고쳐 쓰기: python3 _build/updatepost.py spec.json
주소·처음 올린 날·아래 '다른 글' 링크는 그대로 두고 본문, 제목, 설명, 구조화 데이터, 블로그 목록, llms.txt, sitemap 날짜를 함께 바꾼다. spec 모양은 newpost.py와 같다."""
import json, re, sys, os, html as H, datetime
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B = 'https://www.xn--2z1bn23ca.com'
s = json.load(open(sys.argv[1], encoding='utf-8'))
today = (datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9)))).date().isoformat()
url, e, T, D = f"{B}/blog/{s['slug']}/", H.escape, s['title'], s['desc']
def rd(p): return open(os.path.join(ROOT, p), encoding='utf-8').read()
def wr(p, t): open(os.path.join(ROOT, p), 'w', encoding='utf-8').write(t)
def once(pat, new, t):
    t, n = re.subn(pat, lambda m: new, t, count=1, flags=re.S)
    assert n == 1, pat
    return t
P = f"blog/{s['slug']}/index.html"
h = rd(P)
sec = lambda x: f"<div><p>{x['label']}</p><h2>{x['h2']}</h2>{x['body']}</div>"
art = ('<div class="ccd-article"><div class="ccd-hero"><div><br></div><div><br></div>'
       f"<p>{s['eyebrow']}</p><h1>{s['h1']}</h1><p>{s['lead']}</p><div><p>{s['summary']}</p></div></div>"
       '<div class="ccd-body"><div class="ccd-intro">' + ''.join(f'<p>{p}</p>' for p in s['intro']) + '</div>'
       + ''.join(map(sec, s['sections']))
       + f"<div><div><br></div><p>크크디의 역할</p><h2>{s['role']['h2']}</h2>{s['role']['body']}</div>"
       + f"<div><p>{s['check'].get('label', '한눈에 정리')}</p><h2>{s['check']['h2']}</h2>" + ''.join(f'<div><strong>✓ {b}</strong><br><span>{t}</span></div>' for b, t in s['check']['items']) + '</div>'
       + f"<div><h2>{s['cta']['h2']}</h2><p>{s['cta']['body']}</p><a class=\"ccd-cta-btn\" href=\"{s['cta'].get('href', '../../50/')}\">{s['cta'].get('btn', '정기청소 무료 견적 받기')}</a>"
       + f"<p style=\"font-size:12px;color:#8b95a1;margin-top:12px\">{s['cta']['note']}</p></div></div></div>")
assert len(s['sections']) == 5
st = h.index('<div class="ccd-article">'); d = 0
for m in re.finditer(r'<div\b|</div>', h[st:]):
    d += 1 if m.group() != '</div>' else -1
    if d == 0: en = st + m.end(); break
h = h[:st] + art + h[en:]
old = re.search(r'<title>(.*?) \| 크크디</title>', h).group(1)
h = h.replace(old, T)
h = once(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{e(D)}">', h)
h = once(r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{e(D)}">', h)
pub = re.search(r'"datePublished": "([^"]+)"', h).group(1)
h = re.sub(r'<script type="application/ld\+json">.*?</script>', '', h, flags=re.S)
org = {'@type': 'Organization', 'name': '크크디', 'url': B + '/'}
ld = [{'@context': 'https://schema.org', '@type': 'BlogPosting', 'headline': T, 'description': D, 'url': url, 'datePublished': pub, 'dateModified': today, 'image': B + s['image'], 'author': org,
       'publisher': {'@type': 'Organization', 'name': '크크디', 'logo': {'@type': 'ImageObject', 'url': B + '/img/og.jpg'}}},
      {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in s['faq']]}]
h = h.replace('</head>', ''.join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in ld) + '</head>', 1)
wr(P, h)
b = rd('blog/index.html')
b = once(r'(?<=<a href="\./' + re.escape(s['slug']) + r'/">)<small>.*?</b>', f"<small>{s['category']}</small><b>{e(T)}</b>", b); wr('blog/index.html', b)
m = rd('sitemap.xml')
for u in (url, B + '/blog/'): m = once(r'(?<=<loc>' + re.escape(u) + r'</loc><lastmod>)[^<]*', today, m)
wr('sitemap.xml', m)
l = rd('llms.txt'); l = once(r'- \[[^\]\n]*\]\(' + re.escape(url) + r'\)[^\n]*', f'- [{T}]({url}): {D}', l); wr('llms.txt', l)
print('ok', url, '처음 올린 날', pub)
