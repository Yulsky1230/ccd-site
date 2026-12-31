"""업체 소개 페이지 만들기: python3 _build/vendors.py 자료.json 결과폴더
자료에는 업체 이름이 있으니 이 저장소(공개)에 넣지 않는다. 저장소에는 이름을 가린 _build/vendors-sample.json만 둔다.
자료: {"test": true, "areas": ["서울 강남구", ...], "first": "서울 강남구", "period": "...", "vendors": [
  {"name", "consent": true, "deals": [["학원", 5]], "career", "tax", "serves": ["서울 강남구", "경기 전체", "전국"], "areaText", "near": {"서울 강남구": 2}, "story": [["질문", "답"]]}]}
near는 그 지역에서 계약한 수로, 순서를 정할 때만 쓰고 페이지에는 적지 않는다. intro는 크크디가 실제 기록만으로 쓴 소개 글이고, 업체가 동의한 뒤에만 공개한다. story는 사장님이 직접 적고 동의한 글만 넣는다."""
import json, sys, os, html, re
d = json.load(open(sys.argv[1], encoding='utf-8')); out = sys.argv[2]
e = html.escape
V = d['vendors']
if not d.get('test'):  # 공개 페이지에는 동의한 업체만. 동의 칸이 없거나 true가 아니면 이름도 글도 나가지 않는다
    V = [v for v in V if v.get('consent') is True]
    if not V: raise SystemExit('동의한 업체가 아직 없어서 만들지 않았어요.')
def serves(v, a): return '전국' in v['serves'] or a in v['serves'] or a.split(' ')[0] + ' 전체' in v['serves']
FORM = '../50/?kkd_test=1' if d.get('test') else '../50/'  # 한 업체에만 가는 접수가 생기면 그때 '이 업체에 견적 받기'로 바꾼다
def total(v): return sum(n for _, n in v['deals'])
def order(a): return sorted((i for i, v in enumerate(V) if serves(v, a)), key=lambda i: (-V[i].get('near', {}).get(a, 0), '전국' in V[i]['serves'], i))
areas = [a for a in d['areas'] if order(a)]
first = d['first'] if d['first'] in areas else areas[0]
def eun(s):  # 은/는
    m = re.findall('[가-힣]', s[-1]); return '은' if m and (ord(s[-1]) - 0xAC00) % 28 else '는'
DOWN = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 9l6 6 6-6"/></svg>'
NEXT = '<span class="a"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9 5l7 7-7 7"/></svg></span>'
def card(i, v):
    n = total(v); kinds = '·'.join(k for k, _ in v['deals'][:3]); t = e(v['name'])
    had = f"{e(v['deals'][0][0])} {n}곳과" if len(v['deals']) == 1 else f'{n}곳과'
    rows = ''
    if len(v['deals']) > 1: rows += '<div class="wd"><span>계약한 곳</span><b>' + ', '.join(f'{e(k)} {c}곳' for k, c in v['deals']) + '</b></div>'
    rows += f"<div><span>경력</span><b>{e(v['career'])}</b></div>" if v.get('career') else ''
    rows += '<div><span>세금계산서</span><b>가능해요</b></div>' if v.get('tax') else ''
    rows += f"<div class=\"wd\"><span>가는 지역</span><b>{e(v['areaText'])}</b></div>"
    intro = f'<p class="nt">{e(v["intro"])}</p>' if v.get('intro') else ''
    story = ''.join(f'<h3>{e(q)}</h3><p>{e(a)}</p>' for q, a in v.get('story') or [])
    if story: story = f'<section class="st"><small>{t} 사장님이 직접 적었어요</small>{story}</section>'
    return (f'<article id="v{i}"><button class="k" aria-haspopup="dialog"><strong class="n">{t}</strong><span class="w">{e(kinds)} 계약</span><span class="v">{n}<small>곳</small></span>{NEXT}</button>'
            f'<dialog aria-label="{t}"><div class="h"></div><h2>{t}{eun(v["name"])}<br>{had} 계약했어요</h2>{intro}<div class="t">{rows}</div>{story}<a class="b" href="{FORM}">크크디에서 무료 견적 비교하기</a></dialog></article>')
CSS = """*{box-sizing:border-box}body{margin:0;background:#fff;color:#191f28;font-family:"Pretendard Variable",Pretendard,-apple-system,"Apple SD Gothic Neo","Noto Sans KR",sans-serif;word-break:keep-all;letter-spacing:-.02em}
button{font:inherit;color:inherit;letter-spacing:inherit;border:0;cursor:pointer;text-align:left}.in{max-width:560px;margin:0 auto}
header{height:56px;padding:0 22px;display:flex;align-items:center}header a{color:#191f28;text-decoration:none;font-weight:900;font-size:22px;letter-spacing:-1.5px}header i{font-style:normal;color:#ff5a1f}
h1{font-size:clamp(27px,8.2vw,34px);line-height:1.34;font-weight:800;letter-spacing:-.04em;margin:24px 22px 26px}
.p{position:relative;display:inline-flex;align-items:center;gap:5px;background:#f2f4f6;border-radius:14px;padding:1px 10px 1px 13px}.p svg{width:22px;height:22px;stroke:#8b95a1;fill:none;stroke-width:2.6}.p select{position:absolute;inset:0;width:100%;opacity:0;font-size:16px;cursor:pointer}.p:focus-within{outline:2px solid #191f28}
.g{display:grid;grid-template-columns:1fr 1fr;gap:10px;padding:0 16px}article[hidden]{display:none}article{display:flex}
.k{width:100%;background:#f2f4f6;border-radius:28px;padding:22px 20px;min-height:176px;display:flex;flex-direction:column;position:relative;transition:transform .15s}.k:active{transform:scale(.97)}
.n{font-size:16px;font-weight:700;line-height:1.35}.w{font-size:13.5px;color:#6b7684;margin-top:4px;font-weight:500}.v{margin-top:auto;font-size:40px;font-weight:800;letter-spacing:-.05em;line-height:1}.v small{font-size:19px;font-weight:700;margin-left:2px}
.a{position:absolute;right:16px;bottom:18px;width:34px;height:34px;border-radius:50%;background:#fff;display:flex;align-items:center;justify-content:center}.a svg{width:17px;height:17px;stroke:#4e5968;fill:none;stroke-width:2.6}
.x{grid-column:1/3}.x .k{background:#191f28;color:#fff;min-height:196px;padding:26px 24px}.x .n{font-size:19px}.x .w{color:#b0b8c1;font-size:15px}.x .v{font-size:64px}.x .v small{font-size:26px}.x .a{width:48px;height:48px;right:22px;bottom:24px;background:#333d4b}.x .a svg{width:22px;height:22px;stroke:#fff}
dialog{position:fixed;inset:auto 0 0;width:100%;max-width:560px;margin:0 auto;max-height:88vh;overflow:auto;border:0;background:#fff;color:#191f28;border-radius:32px 32px 0 0;padding:12px 24px 0}dialog[open]{animation:up .28s cubic-bezier(.2,.8,.2,1)}dialog::backdrop{background:rgba(0,0,0,.45)}@keyframes up{from{transform:translateY(100%)}}
.h{width:40px;height:5px;border-radius:9px;background:#e5e8eb;margin:0 auto 28px}h2{font-size:27px;line-height:1.32;font-weight:800;letter-spacing:-.04em;margin:0 0 22px}
.t{display:grid;grid-template-columns:1fr 1fr;gap:10px}.t div{background:#f2f4f6;border-radius:22px;padding:18px}.t .wd{grid-column:1/3}.t span{display:block;color:#6b7684;font-size:13.5px;font-weight:500;margin-bottom:6px}.t b{font-size:19px;font-weight:700;line-height:1.4}.t .wd b{font-size:17px}
.nt{font-size:16.5px;line-height:1.7;color:#4e5968;margin:-8px 0 24px;letter-spacing:-.01em}
.st{margin:30px 0 6px}.st small{color:#6b7684;font-size:13.5px;font-weight:500}.st h3{font-size:19px;line-height:1.4;margin:12px 0 8px}.st p{font-size:16px;line-height:1.7;color:#4e5968;margin:0 0 20px;letter-spacing:-.01em}
.b{position:sticky;bottom:20px;display:block;width:100%;background:#ff5a1f;color:#fff;text-align:center;font-weight:700;font-size:17px;border-radius:18px;padding:19px 0;margin:22px 0 28px;text-decoration:none}
.f{color:#8b95a1;font-size:12.5px;line-height:1.6;padding:18px 24px 0;margin:0}footer{background:#f2f4f6;color:#8b95a1;font-size:12.5px;line-height:1.7;margin-top:40px;padding:24px 22px 60px}footer a{color:#4e5968;margin-right:12px}
.r{padding:44px 24px 0}.r h2{margin:0 0 6px;font-size:24px}.r h3{font-size:18px;margin:26px 0 8px;line-height:1.4}.r ul{margin:10px 0 0;padding:0 0 0 18px}.r p,.r li{font-size:16px;line-height:1.75;color:#4e5968;margin:0;letter-spacing:-.01em}@media(prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}"""
JS = """(function(){var O=%s,S=document.querySelector('.p select'),L=document.querySelector('.p b'),G=document.querySelector('.g'),A=[].slice.call(G.children);
function draw(a){L.textContent=a;A.forEach(function(x){x.hidden=true;x.className='';});(O[a]||[]).forEach(function(i,k){var x=A[i];x.hidden=false;if(!k)x.className='x';G.appendChild(x);});}
S.addEventListener('change',function(){draw(S.value);});draw(S.value);
A.forEach(function(x){var d=x.querySelector('dialog');x.querySelector('.k').addEventListener('click',function(){d.showModal();document.body.style.overflow='hidden';d.scrollTop=0;});d.addEventListener('close',function(){document.body.style.overflow='';});d.addEventListener('click',function(ev){if(ev.target===d&&ev.clientY<d.getBoundingClientRect().top)d.close();});
});})();"""
# 여기부터 AI와 검색이 읽는 글: 접히지 않은 문장으로, 자료에 있는 사실만 쓴다
def ro(s):  # 과/와
    m = re.findall('[가-힣]', s[-1]); return '과' if m and (ord(s[-1]) - 0xAC00) % 28 else '와'
def say(v):
    k = ', '.join(f'{a} {n}곳' for a, n in v['deals'])
    c = f"경력은 {v['career']}이고, 세금계산서를 받을 수 있어요." if v.get('career') and v.get('tax') else f"경력은 {v['career']}이에요." if v.get('career') else ''
    return ' '.join(x for x in [f"{v['name']}{eun(v['name'])} {v['areaText']}에 가는 정기청소 업체예요. 크크디 고객 중 {k}{ro(k)} 계약했어요.", c, v.get('intro', '')] if x)
def who(kind):
    L = sorted((v for v in V if kind in dict(v['deals'])), key=lambda v: -dict(v['deals'])[kind])
    return [f"{v['name']}: {kind} {dict(v['deals'])[kind]}곳과 계약, {v['areaText']}" for v in L]
Q = [(q, f'크크디 고객 중 {k}{ro(k)} 실제로 계약한 업체가 {len(who(k))}곳 있어요. 가는 지역을 보고, 2곳쯤 견적을 받아 비교해 보세요.', who(k))
     for q, k in (('사무실 정기청소 업체 추천해 주세요', '사무실'), ('병원 청소 업체 어디서 구해요?', '병원'), ('학원 청소 업체 추천해 주세요', '학원')) if who(k)]
Q.append(('정기청소 업체 견적을 비교할 수 있는 곳 있나요?', '크크디에서 무료로 비교할 수 있어요. 업종, 지역, 평수, 횟수를 남기면 조건에 맞는 업체 2곳이 직접 연락해 견적을 드려요. 청소 비용은 고른 업체에 바로 내면 돼요.', []))
READ = '<section class="r"><h2>어떤 업체인가요?</h2>' + ''.join(f"<h3>{e(v['name'])}</h3><p>{e(say(v))}</p>" for v in V) + '</section><section class="r"><h2>자주 묻는 질문</h2>' + ''.join(f'<h3>{e(q)}</h3><p>{e(a)}</p>' + ('<ul>' + ''.join(f'<li>{e(x)}</li>' for x in w) + '</ul>' if w else '') for q, a, w in Q) + '</section>'
LD = [{'@context': 'https://schema.org', '@type': 'ItemList', 'name': '크크디 고객과 계약한 정기청소 업체', 'numberOfItems': len(V), 'itemListElement': [
        {'@type': 'ListItem', 'position': n + 1, 'item': {'@type': 'Organization', 'name': v['name'], 'description': say(v), 'areaServed': v['serves']}} for n, v in enumerate(V)]},
      {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': ' '.join([a] + [x + '.' for x in w])}} for q, a, w in Q]}]
LDS = '<script type="application/ld+json">' + json.dumps(LD, ensure_ascii=False).replace('<', '\\u003c') + '</script>'
ROBOTS = '<meta name="robots" content="noindex,nofollow">' if d.get('test') else ''
opts = ''.join(f'<option{" selected" if a == first else ""}>{e(a)}</option>' for a in areas)
page = f"""<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">{ROBOTS}<title>계약 경험 있는 정기청소 업체 {len(V)}곳 | 크크디</title><meta name="description" content="크크디 고객과 실제로 계약한 정기청소 업체를 지역별로 볼 수 있어요. 계약한 업종, 경력, 가는 지역을 확인하세요."><meta name="theme-color" content="#ffffff"><link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css"><style>{CSS}</style>{LDS}</head><body><div class="in"><header><a href="../">크크디<i>.</i></a></header><main><h1><span class="p"><b>{e(first)}</b>{DOWN}<select aria-label="지역 고르기">{opts}</select></span>에 오는<br>계약 경험 있는<br>청소업체예요</h1><div class="g">{''.join(card(i, v) for i, v in enumerate(V))}</div><p class="f">{e(d['period'])}</p>{READ}</main></div><footer><div class="in"><a href="../privacy/">개인정보처리방침</a><a href="../terms/">이용약관</a><a href="https://pf.kakao.com/_bxdDCn">카카오톡 문의</a><br>크크디 컴퍼니 · 대표 박혜율 · 사업자등록번호 102-59-00833 · 경기도 남양주시 경춘로 490, 9074호 · ccd240821@gmail.com</div></footer><script>{JS % json.dumps({a: order(a) for a in areas}, ensure_ascii=False)}</script></body></html>"""
os.makedirs(out, exist_ok=True); open(os.path.join(out, 'index.html'), 'w', encoding='utf-8').write(page); print('ok', out, len(V), '곳', len(areas), '지역')
