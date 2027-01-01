"""업체 소개(/vendors/)를 공개할 때 한 번: 홈, 블로그 글, sitemap.xml, llms.txt에 주소를 넣는다. 여러 번 돌려도 한 번만 들어간다.
python3 _build/vendors-open.py"""
import os, re, glob, datetime
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
U = 'https://www.xn--2z1bn23ca.com/vendors/'
today = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).date().isoformat()
def put(p, anchor, new, mark):
    s = open(p, encoding='utf-8').read()
    if mark in s: return 0
    assert s.count(anchor) == 1, (p, s.count(anchor))
    open(p, 'w', encoding='utf-8').write(s.replace(anchor, anchor + new)); return 1
n = 0
for p in sorted(glob.glob('blog/*/index.html')):
    if 'move-in' in p or '<p class="ccd-more">' not in open(p, encoding='utf-8').read(): continue
    n += put(p, '<p class="ccd-more">', '<a href="../../vendors/">사장님들이 실제로 고른 정기청소 업체 보기<i>›</i></a>', '../../vendors/')
a = './blog/regular-cleaning-contract-cases/'
h = open('index.html', encoding='utf-8').read()
m = re.search(r'<a href="' + re.escape(a) + r'"><span>[^<]*</span><i>›</i></a>', h)
n += put('index.html', m.group(0), '<a href="./vendors/"><span>사장님들이 실제로 고른 정기청소 업체는 어디예요?</span><i>›</i></a>', './vendors/')
n += put('sitemap.xml', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n', f'  <url><loc>{U}</loc><lastmod>{today}</lastmod></url>\n', U)
l = open('llms.txt', encoding='utf-8').read()
m = re.search(r'- 이용 사례:[^\n]*\n', l)
n += put('llms.txt', m.group(0), f'- 사장님들이 실제로 고른 정기청소 업체(지역별, 업종별 계약한 곳 수): {U}\n', U)
print(n, '곳에 넣음')
