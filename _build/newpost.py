"""크크디 블로그 새 글 만들기: python3 _build/newpost.py spec.json
spec: slug, title, desc, category, eyebrow, h1(<br> 허용), lead(<br> 허용), summary, intro[], sections[{label,h2,body}](5개),
role{h2,body}, check{h2,items[[b,s]]}, cta{h2,body,note}, faq[[q,a]](선택), image(선택, /img/... )
템플릿 = 학원 글(회색 토스 스타일, 본문 1개). 블로그 목록·sitemap·llms.txt 자동 추가."""
import json, re, sys, os, html as H, datetime
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B = 'https://www.xn--2z1bn23ca.com'
TPL = os.path.join(ROOT, 'blog/academy-regular-cleaning-37/index.html')
s = json.load(open(sys.argv[1]))
today = datetime.date.today().isoformat()
url = f"{B}/blog/{s['slug']}/"
h = open(TPL, encoding='utf-8').read()
T, D = s['title'], s['desc']
e = H.escape
def sec(x): return f"<div><p>{x['label']}</p><h2>{x['h2']}</h2>{x['body']}</div>"
art = ('<div class="ccd-article"><div class="ccd-hero"><div><br></div><div><br></div>'
       f"<p>{s['eyebrow']}</p><h1>{s['h1']}</h1><p>{s['lead']}</p><div><p>{s['summary']}</p></div></div>"
       '<div class="ccd-body"><div class="ccd-intro">' + ''.join(f'<p>{p}</p>' for p in s['intro']) + '</div>'
       + ''.join(sec(x) for x in s['sections'])
       + f"<div><div><br></div><p>크크디의 역할</p><h2>{s['role']['h2']}</h2>{s['role']['body']}</div>"
       + f"<div><p>{s['check'].get('label','한눈에 정리')}</p><h2>{s['check']['h2']}</h2>" + ''.join(f'<div><strong>✓ {b}</strong><br><span>{t}</span></div>' for b, t in s['check']['items']) + '</div>'
       + f"<div><h2>{s['cta']['h2']}</h2><p>{s['cta']['body']}</p><a class=\"ccd-cta-btn\" href=\"{s['cta'].get('href', '../../50/')}\">{s['cta'].get('btn', '정기청소 무료 견적 받기')}</a>"
       + (f"<p style=\"font-size:12px;color:#8b95a1;margin-top:12px\">{s['cta']['note']}</p>" if s['cta'].get('note') else '') + '</div></div></div>')
st = h.find('<div class="ccd-article">'); d = 0
for m in re.finditer(r'<div\b|</div>', h[st:]):
    d += 1 if m.group() != '</div>' else -1
    if d == 0: en = st + m.end(); break
h = h[:st] + art + h[en:]
old_t = re.search(r'<title>(.*?) \| 크크디</title>', h).group(1)
h = h.replace(old_t, T)
h = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{e(D)}">', h, count=1)
h = re.sub(r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{e(D)}">', h, count=1)
h = h.replace(f'{B}/blog/academy-regular-cleaning-37/', url)
h = re.sub(r'(<span class="category"[^>]*>)\[[^\]]*\]', r'\g<1>[' + s['category'] + ']', h, count=1)
img = s.get('image', '/img/og.jpg')
h = h.replace('url(/img/hero/academy.webp)', f'url({img})')
h = re.sub(r'<script type="application/ld\+json">.*?</script>', '', h, flags=re.S)
ld = [{'@context': 'https://schema.org', '@type': 'BlogPosting', 'headline': T, 'description': D, 'url': url, 'datePublished': today, 'dateModified': today,
       'image': B + img, 'author': {'@type': 'Organization', 'name': '크크디', 'url': B + '/'}, 'publisher': {'@type': 'Organization', 'name': '크크디', 'logo': {'@type': 'ImageObject', 'url': B + '/img/og.jpg'}}}]
if s.get('faq'):
    ld.append({'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in s['faq']]})
h = h.replace('</head>', ''.join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in ld) + '</head>', 1)
os.makedirs(os.path.join(ROOT, 'blog', s['slug']), exist_ok=True)
open(os.path.join(ROOT, 'blog', s['slug'], 'index.html'), 'w', encoding='utf-8').write(h)
p = os.path.join(ROOT, 'blog/index.html'); bi = open(p, encoding='utf-8').read()
if f'./{s["slug"]}/' not in bi:
    bi = bi.replace('<ul class="blist">', f'<ul class="blist"><li><a href="./{s["slug"]}/"><small>{s["category"]}</small><b>{e(T)}</b></a></li>', 1); open(p, 'w', encoding='utf-8').write(bi)
p = os.path.join(ROOT, 'sitemap.xml'); sm = open(p, encoding='utf-8').read()
sm = re.sub(r'(<loc>' + re.escape(B) + r'/blog/</loc><lastmod>)[^<]*', r'\g<1>' + today, sm)
if url not in sm: sm = sm.replace(f'<url><loc>{B}/blog/</loc>', f'<url><loc>{url}</loc><lastmod>{today}</lastmod></url>\n  <url><loc>{B}/blog/</loc>', 1)
open(p, 'w', encoding='utf-8').write(sm)
p = os.path.join(ROOT, 'llms.txt'); lt = open(p, encoding='utf-8').read()
if url not in lt: lt = lt.replace('## 견적 사례 블로그\n', f'## 견적 사례 블로그\n- [{T}]({url}): {D}\n', 1); open(p, 'w', encoding='utf-8').write(lt)
print('ok', url)
