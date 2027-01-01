"""계약 건수가 든 글을 한 번에 새 숫자로: python3 _build/cases.py 숫자.json
숫자.json은 바른오더에서 센 합계만 든 파일(이름·번호 없음, 금액은 5건 이상 모인 칸만).
고치는 곳: 실제 계약 N건 글, 학원·병원·견적 비교 글, 홈 질문 답, llms.txt, 업체 소개의 학원 금액, 블로그 목록, sitemap.
문장을 못 찾거나 이야기가 달라지면(1위가 바뀜, 건수가 크게 줆) 아무것도 쓰지 않고 멈춘다."""
import datetime, json, os, re, subprocess, sys, tempfile
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
j = json.load(open(sys.argv[1], encoding='utf-8'))
N, A, D, W = j['total'], j['amt'], j['days'], j['why']
y, m, d = map(int, j['asof'].split('-'))
today = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).date().isoformat()
UNTIL = f"{y}년 {m}월 {d}일" if y > 2026 else f"{m}월 {d}일"
SINCE, SPAN = f"2026년 12월 18일부터 {UNTIL}까지", f"2026년 12월 18일~{UNTIL}"
ind = sorted(j['ind'].items(), key=lambda x: (x[0] == '기타', -x[1], x[0]))
if len(ind) > 6: ind = ind[:5] + [('그 밖', sum(n for _, n in ind[5:]))]
ind = [('그 밖' if k == '기타' else k, n) for k, n in ind]
IND = ', '.join(f'{k} {n}건' for k, n in ind)
hak, hos = j['ind']['학원'], j['ind']['병원']
h3 = j['hosp']['주 5~7회'] + j['hosp']['주 3~4회']
why = sorted(W.items(), key=lambda x: -x[1])
POST = 'blog/regular-cleaning-contract-cases/index.html'
rd = lambda p: open(p, encoding='utf-8').read()
was = int(re.search(r'<title>정기청소 실제 계약 (\d+)건', rd(POST)).group(1))
# 글의 이야기가 그대로 맞는지
assert N >= was * .9, f'계약이 {was}건에서 {N}건으로 줄었어요. 세는 법부터 보세요'
assert sum(j['ind'].values()) == N == sum(j['region'].values()) and sum(j['hosp'].values()) == hos, '합계가 안 맞아요'
assert ind[0][0] == '학원' and why[0][0] == '친절한 응대' and W['친절한 응대'] > W['가격'], '1위가 바뀌었어요. 글 제목을 사람이 고쳐야 해요'
assert h3 * 2 > hos and D['d7'] * 2 > N, '절반을 넘는다는 말이 안 맞아요'
assert all(A[k]['lo'] and A[k]['pn'] >= 5 for k in ('m', 'w1', 'w2', 'hosp')), '금액이 5건 안 모였어요'
won = lambda k: f"{A[k]['lo']}~{A[k]['hi']}만원"
row = lambda xs: '<div>' + ''.join(f'<div><strong>{a}</strong> <span>{b}</span></div>' for a, b in xs) + '</div>'
R = j['region']
sec = lambda label, h2, body: {'label': label, 'h2': h2, 'body': body}
spec = {
 'slug': 'regular-cleaning-contract-cases', 'category': '계약 사례', 'image': '/img/hero/academy.webp',
 'title': f'정기청소 실제 계약 {N}건: 한 달에 얼마, 며칠 만에 계약했나요?',
 'desc': f'크크디에서 업체를 만나 실제로 계약한 정기청소 {N}건이에요. {IND}의 횟수, 월 금액, 계약까지 걸린 날을 정리했어요.',
 'eyebrow': '정기청소 실제 계약 사례', 'h1': '정기청소,<br>실제로 얼마에 계약했나요?', 'lead': f'크크디에서 업체를 만나<br>계약한 {N}건을 정리했어요.',
 'summary': f"학원은 주 1회에 월 {won('w1')}, 주 2회에 월 {won('w2')}으로 계약했어요. 신청하고 일주일 안에 계약한 곳이 {N}건 중 {D['d7']}건이에요.",
 'intro': ['견적 예시는 많지만, 실제로 계약한 금액은 찾기 어려워요.', f'크크디(크크디.com)가 연결한 업체가 {SINCE} <strong>계약했다고 알려 준 {N}건</strong>이에요. 테스트와 연결이 취소된 건은 뺐어요.'],
 'sections': [
  sec('업종', f'학원이 {hak}건으로<br>가장 많아요', row((k, f'{n}건') for k, n in ind) + '<p>' + ', '.join(f"{k} {R[k]}건" for k in ('서울', '경기', '인천') if R.get(k)) + (f", 그 밖의 지역 {R['그 밖']}건" if R.get('그 밖') else '') + '이에요.</p>'),
  sec('학원 계약 금액', f"학원은 주 1회에<br>월 {A['w1']['mid']}만원이 가운데예요", row((t, f"월 {won(k)} ({A[k]['pn']}건)") for t, k in (('월 1~2회', 'm'), ('주 1회', 'w1'), ('주 2회', 'w2')))
      + f"<p>업체가 금액을 알려 준 학원만 셌어요. 주 1회는 {A['w1']['s0']}~{A['w1']['s1']}평, 주 2회는 {A['w2']['s0']}~{A['w2']['s1']}평 학원이 계약했어요.</p>"),
  sec('병원 계약', f'병원은 {hos}건 중 {h3}건이<br>주 3회 이상이에요', row((k, f"{j['hosp'][k]}건") for k in ('주 5~7회', '주 3~4회', '주 1~2회', '월 1~2회') if j['hosp'][k])
      + f"<p>{A['hosp']['s0']}평부터 {A['hosp']['s1']}평까지 있었어요. 금액을 알려 준 {A['hosp']['pn']}건은 월 {A['hosp']['lo']}만원부터 {A['hosp']['hi']}만원까지로, 횟수와 평수에 따라 차이가 컸어요.</p>"),
  sec('계약까지 걸린 날', f"{N}건 중 {D['d7']}건이<br>일주일 안에 계약했어요", row([('3일 안', f"{D['d3']}건"), ('4~7일', f"{D['d7'] - D['d3']}건"), ('일주일 넘게', f"{N - D['d7']}건")])
      + '<p>신청한 때부터 업체가 계약했다고 알려 준 때까지 센 날이에요. 실제 계약은 이보다 조금 빠를 수 있어요.</p>'),
  sec('계약한 이유', '가격보다<br>친절한 응대가 먼저였어요', row((k, f'{n}건') for k, n in why) + f"<p>고객이 무엇을 보고 정한 것 같은지 업체에 물은 답이에요. {j['whyn']}건이 답했고 여러 개를 고를 수 있었어요.</p>")],
 'role': {'h2': '조건에 맞는<br>업체 2곳을 연결해요', 'body': '<p>크크디는 지역, 평수, 횟수, 청소 범위를 확인하고 조건에 맞는 업체 2곳을 골라 연결해요.</p><p>신청과 견적 비교는 무료이고 계약 의무는 없어요. 서울·경기·인천 중심으로 운영해요.</p>'},
 'check': {'label': '계약 전에 볼 것', 'h2': '내 견적과<br>이렇게 비교하세요', 'items': [['횟수', '같은 횟수의 금액끼리'], ['평수', '비슷한 크기인지'], ['청소 범위', '화장실·유리가 들어가는지'], ['상담', '질문에 친절하게 답하는지']]},
 'cta': {'h2': '우리 사업장은 얼마일까요?<br>2곳만 받아 보세요', 'body': '조건만 남기면 크크디가 맞는 업체 2곳을 골라 연결해요.', 'note': f'기준: {SPAN} 업체가 크크디 고객과 계약했다고 알려 준 정기청소 {N}건. 금액은 업체가 적은 월 청소비이고, 현장마다 달라요.'},
 'faq': [['학원 정기청소는 실제로 얼마에 계약하나요?', f"크크디에서 업체를 만나 계약한 학원은 주 1회 월 {won('w1')}({A['w1']['pn']}건), 주 2회 월 {won('w2')}({A['w2']['pn']}건), 월 1~2회 월 {won('m')}({A['m']['pn']}건)이었어요. {SPAN} 기준이에요."],
         ['정기청소 업체를 구하는 데 며칠 걸리나요?', f"크크디에서 계약한 {N}건 중 {D['d3']}건은 신청 뒤 3일 안에, {D['d7']}건은 일주일 안에 계약했어요."],
         ['병원은 청소를 주 몇 회로 계약하나요?', f'크크디에서 계약한 병원 {hos}건 중 {h3}건이 주 3회 이상이었어요.']]}
# 다른 곳의 문장: (파일, 찾을 모양, 새 문장, 나와야 하는 횟수)
AC, HO, QU = ('blog/' + s + '/index.html' for s in ('academy-cleaning-company-recommend', 'where-to-find-hospital-cleaning-company', 'where-to-compare-cleaning-quotes'))
LINK = (r'정기청소 실제 계약 \d+건, 얼마에 했나요\?', f'정기청소 실제 계약 {N}건, 얼마에 했나요?', 1)
JOBS = [
 (AC, *LINK), (HO, *LINK), (QU, *LINK),
 (AC, r'<p>2026년 12월 18일부터 [^<]*<strong>학원 \d+건이 크크디에서[^<]*</strong>했어요\.[^<]*</p>', f"<p>{SINCE} <strong>학원 {hak}건이 크크디에서 만난 업체와 실제로 계약</strong>했어요. 주 1회는 월 {won('w1')}, 주 2회는 월 {won('w2')}이었어요.</p>", 1),
 (HO, r'<p>2026년 12월 18일부터 [^<]*<strong>병원 \d+건이 크크디에서[^<]*</strong>했어요\.[^<]*</p>', f'<p>{SINCE} <strong>병원 {hos}건이 크크디에서 만난 업체와 실제로 계약</strong>했어요. {hos}건 중 {h3}건이 주 3회 이상이었어요.</p>', 1),
 (QU, r'<p>2026년 12월 18일부터 [^<]*<strong>\d+건이 크크디에서[^<]*</strong>했어요\.[^<]*</p>', f"<p>{SINCE} <strong>{N}건이 크크디에서 만난 업체와 실제로 계약</strong>했어요. 그중 {D['d7']}건은 신청하고 일주일 안이었어요.</p>", 1),
 ('index.html', r'2026년 12월 18일부터 [^<"]{2,20}까지 정기청소 \d+건이 크크디에서 만난 업체와 계약했습니다\. [^<"]*?건입니다\.', f'{SINCE} 정기청소 {N}건이 크크디에서 만난 업체와 계약했습니다. {IND}입니다.', 2),
 ('index.html', r'(?:2026년 )?12월 18일부터 [^<"]{2,20}까지는 병원 \d+건이 실제로 계약했습니다\.', f'{SINCE}는 병원 {hos}건이 실제로 계약했습니다.', 2),
 ('index.html', r'실제로 계약한 \d+곳, 한 달에 얼마였나요\?', f'실제로 계약한 {N}곳, 한 달에 얼마였나요?', 1),
 ('llms.txt', r'- 실제 계약: 2026년 12월 18일~[^\n]*?만원\. 자세히:', f"- 실제 계약: {SPAN} 업체가 알려 준 정기청소 계약 {N}건({', '.join(f'{k} {n}' for k, n in ind)}). 학원은 주 1회 월 {won('w1')}, 주 2회 월 {won('w2')}. 자세히:", 1),
 ('_build/vendors-page.mjs', r'실제로 정한 금액은 주 1회 월 \d+만~\d+만원, 주 2회 월 \d+만~\d+만원이었어요\([^)]*\)', f"실제로 정한 금액은 주 1회 월 {A['w1']['lo']}만~{A['w1']['hi']}만원, 주 2회 월 {A['w2']['lo']}만~{A['w2']['hi']}만원이었어요({y}년 {m}월 기준)", 1)]
out = {}
for p, pat, new, n in JOBS:
    out[p], c = re.subn(pat, lambda _: new, out.get(p) or rd(p))
    assert c == n, f'{p}: {n}번 나와야 하는데 {c}번: {pat}'
base = 'https://www.xn--2z1bn23ca.com/'
for p in (AC, HO, QU): out[p], c = re.subn(r'("dateModified": ")[^"]*', rf'\g<1>{today}', out[p]); assert c == 1, p
sm = rd('sitemap.xml')
for u in [base] + [base + p[:-10] for p in (AC, HO, QU)]:
    sm, c = re.subn(r'(<loc>' + re.escape(u) + r'</loc><lastmod>)[^<]*', rf'\g<1>{today}', sm); assert c == 1, u
out['sitemap.xml'] = sm
for p, t in out.items(): open(p, 'w', encoding='utf-8').write(t)
with tempfile.NamedTemporaryFile('w', suffix='.json', encoding='utf-8') as f:
    json.dump(spec, f, ensure_ascii=False); f.flush()
    subprocess.run([sys.executable, '_build/updatepost.py', f.name], check=True)
print(f'{was}건 → {N}건, 기준 {SPAN}')
