#!/usr/bin/env python3
"""크크디 정적 사이트 생성기. src(이 폴더)의 md를 읽어 ../ccd-site 에 HTML을 만든다."""
import html, os, re, json

SRC = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(SRC)
SITE = 'https://크크디.com'

CSS = """
:root{--o:#FF5A1F;--od:#E8470F;--ot:#FFF1EA;--bg:#F2F4F6;--t1:#191F28;--t2:#4E5968;--t3:#8B95A1;--ln:#E5E8EB}
*{box-sizing:border-box}html{-webkit-text-size-adjust:100%}
body{margin:0;background:#fff;color:var(--t1);font-family:Pretendard,-apple-system,BlinkMacSystemFont,"Apple SD Gothic Neo","Malgun Gothic",sans-serif;line-height:1.7;word-break:keep-all;overflow-wrap:anywhere;-webkit-font-smoothing:antialiased}
a{color:inherit}
.top{position:sticky;top:0;z-index:10;background:rgba(255,255,255,.94);backdrop-filter:blur(8px);border-bottom:1px solid var(--ln)}
.top .in{max-width:960px;margin:0 auto;display:flex;align-items:center;gap:18px;padding:12px 20px}
.logo{font-weight:800;font-size:20px;color:var(--o);text-decoration:none;letter-spacing:-.5px;margin-right:auto}
.top nav a{font-size:15px;color:var(--t2);text-decoration:none}
.wrap{max-width:760px;margin:0 auto;padding:0 20px}
.hero{background:var(--ot);padding:56px 0 44px}
.eyebrow{display:inline-block;font-size:14px;font-weight:700;color:var(--o);background:#fff;border-radius:99px;padding:4px 12px;margin:0 0 14px}
h1{font-size:30px;line-height:1.35;letter-spacing:-.8px;margin:0 0 14px}
h2{font-size:23px;line-height:1.4;letter-spacing:-.5px;margin:6px 0 12px}
h3{font-size:17px;margin:18px 0 4px}
p{font-size:16.5px;margin:0 0 12px;color:var(--t1)}
.lead{font-size:17.5px;color:var(--t2)}
.sec{padding:40px 0;border-bottom:8px solid var(--bg)}
.kicker{font-size:14px;font-weight:700;color:var(--o);margin:0}
ul.cards{list-style:none;padding:0;margin:16px 0 0;display:grid;gap:10px}
ul.cards li{background:var(--bg);border-radius:16px;padding:14px 16px;font-size:16px}
ul.cards li b{display:block;font-size:16.5px;margin-bottom:2px}
.note{background:var(--bg);border-left:4px solid var(--o);border-radius:10px;padding:14px 16px;margin:16px 0;font-size:15.5px;color:var(--t2)}
.btn{display:inline-flex;align-items:center;justify-content:center;gap:6px;background:var(--o);color:#fff;font-weight:700;font-size:17px;text-decoration:none;border-radius:14px;padding:15px 22px;min-width:220px}
.btn:hover{background:var(--od)}.btn.sub{background:#fff;color:var(--t1);border:1px solid var(--ln)}
.btns{display:flex;flex-wrap:wrap;gap:10px;margin-top:20px}
.cta{background:var(--t1);color:#fff;text-align:center;padding:48px 20px}.cta h2,.cta p{color:#fff}
.glist{list-style:none;padding:0;margin:0}.glist a{display:block;text-decoration:none;padding:16px 0;border-bottom:1px solid var(--ln)}
.glist .n{color:var(--o);font-weight:800;margin-right:8px}.glist b{font-size:17px}.glist span{display:block;color:var(--t2);font-size:15px}
details{border-bottom:1px solid var(--ln);padding:14px 0}summary{font-weight:700;font-size:16.5px;cursor:pointer}details p{margin-top:8px;color:var(--t2)}
.legal h2{font-size:19px;margin-top:28px}.legal p,.legal li{font-size:15.5px}
footer{background:var(--bg);color:var(--t3);font-size:13.5px;padding:28px 20px 40px}footer .in{max-width:960px;margin:0 auto}footer a{color:var(--t2);margin-right:14px}
@media(max-width:560px){h1{font-size:26px}h2{font-size:21px}.top nav a{font-size:14px}.top .in{gap:12px}}
"""

FOOT = """<footer><div class="in"><p style="margin:0 0 8px"><a href="{r}privacy/">개인정보처리방침</a><a href="{r}terms/">이용약관</a><a href="https://pf.kakao.com/_bxdDCn">카카오톡 문의</a></p>
크크디 컴퍼니 · 대표 박혜율 · 사업자등록번호 102-59-00833<br>경기도 남양주시 경춘로 490, 9074호 · ccd240821@gmail.com</div></footer>"""


def page(path, title, desc, body, depth):
    r = '../' * depth
    head = (f'<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{html.escape(title)}</title><meta name="description" content="{html.escape(desc)}">'
            f'<meta property="og:title" content="{html.escape(title)}"><meta property="og:description" content="{html.escape(desc)}"><meta property="og:type" content="website">'
            f'<link rel="canonical" href="{SITE}/{path}">'
            '<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css">'
            f'<link rel="stylesheet" href="{r}site.css"></head><body>'
            f'<header class="top"><div class="in"><a class="logo" href="{r}">크크디</a><nav><a href="{r}26/">청소 가이드</a> <a href="{r}blog/">블로그</a></nav></div></header>')
    full = head + '<main>' + body + '</main>' + FOOT.format(r=r) + '</body></html>\n'
    d = os.path.join(OUT, path)
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, 'index.html'), 'w', encoding='utf-8') as f:
        f.write(full)


def inline(t):
    t = html.escape(t)
    return re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', t)


def md_sections(text):
    """:: kicker / ## / ### / - / > / paragraph → HTML sections"""
    out, cur, in_list = [], [], False
    def close_list():
        nonlocal in_list
        if in_list:
            cur.append('</ul>'); in_list = False
    def flush():
        close_list()
        if cur:
            out.append('<section class="sec"><div class="wrap">' + ''.join(cur) + '</div></section>')
            cur.clear()
    for line in text.strip().split('\n'):
        line = line.rstrip()
        if not line:
            continue
        if line.startswith(':: '):
            flush(); cur.append(f'<p class="kicker">{inline(line[3:])}</p>')
        elif line.startswith('## '):
            close_list(); cur.append(f'<h2>{inline(line[3:])}</h2>')
        elif line.startswith('### '):
            close_list(); cur.append(f'<h3>{inline(line[4:])}</h3>')
        elif line.startswith('- '):
            if not in_list:
                cur.append('<ul class="cards">'); in_list = True
            item = line[2:]
            m = re.match(r'\*\*(.+?)\*\*\s*(.*)', item)
            cur.append(f'<li><b>{html.escape(m.group(1))}</b>{inline(m.group(2))}</li>' if m else f'<li>{inline(item)}</li>')
        elif line.startswith('> '):
            close_list(); cur.append(f'<div class="note">{inline(line[2:])}</div>')
        else:
            close_list(); cur.append(f'<p>{inline(line)}</p>')
    flush()
    return ''.join(out)


def cta(r, txt='사업장 조건을 입력하면 적합한 업체를 직접 선별·매칭해드립니다.'):
    return (f'<section class="cta"><h2>검증된 청소업체,<br>크크디가 찾아드립니다</h2><p>{txt}</p>'
            f'<div class="btns" style="justify-content:center"><a class="btn" href="{r}50/">무료 매칭 신청하기 →</a></div></section>')


def load_guides():
    g = {}
    t1 = open(os.path.join(SRC, 'guide', '1.md'), encoding='utf-8').read()
    meta, body = t1.split('\n\n', 1)
    title = re.search(r'title: (.*)', meta).group(1); lead = re.search(r'lead: (.*)', meta).group(1)
    # 1.md 은 단락 첫 줄이 kicker
    body = re.sub(r'(?m)^(정기청소의 핵심|기본 관리 범위|업체 선택 기준|크크디의 역할|한눈에 확인하기)$', r':: \1', body)
    g[1] = (title, lead, body)
    raw = open(os.path.join(SRC, 'guides-2-15.md'), encoding='utf-8').read()
    for block in raw.split('@@ ')[1:]:
        head, body = block.split('\n', 1)
        n, title, lead = [x.strip() for x in head.split('|', 2)]
        g[int(n)] = (title, lead, body)
    return g


GUIDE_ORDER = [  # /26 목록 순서 (원본 사이트 기준)
    (1, '사업장 정기청소란?', '한 번의 청소가 아닌 꾸준한 유지 관리의 개념을 알아봅니다.'),
    (2, '왜 평수별 예상 견적을 파악할까요?', '정기청소 견적을 합리적으로 비교하는 기준을 확인합니다.'),
    (4, '왜 바닥 청소가 중요할까요?', '공간의 첫인상을 좌우하는 바닥 관리 기준을 확인합니다.'),
    (5, '같은 평수인데 왜 청소 방법은 다를까요?', '업종과 이용 환경에 따라 달라지는 청소 기준을 알아봅니다.'),
    (7, '정기청소 업체의 품질은 어떻게 확인할까요?', '작업 기준과 요청사항 관리, 인수인계 체계를 확인합니다.'),
    (8, '크크디는 왜 운영 데이터를 함께 볼까요?', '경력뿐 아니라 업종과 규모 등 실제 수행 조건을 비교합니다.'),
    (9, '정기청소 업체 매칭은 어떻게 진행될까요?', '조건 입력부터 업체 2곳의 견적 확인까지 안내합니다.'),
    (10, '정기청소 업체를 선택할 때 왜 지속성이 중요할까요?', '시간이 지나도 품질을 유지할 수 있는 업체의 기준을 알아봅니다.'),
    (11, '정기청소 비용은 어떻게 합리적으로 비교할까요?', '횟수와 범위가 같은 조건에서 견적을 비교하는 방법입니다.'),
    (12, '어떤 사업장이 크크디와 잘 맞을까요?', '크크디 매칭을 활용하기 적합한 사업장 조건을 확인합니다.'),
    (13, '정기청소를 시작하기 가장 좋은 시점은 언제일까요?', '신규 오픈과 이전, 기존 업체 변경 시점을 알아봅니다.'),
    (14, '정기청소를 맡기면 무엇이 달라질까요?', '청결 상태와 직원·관리자의 업무 부담 변화를 확인합니다.'),
    (15, '크크디가 생각하는 좋은 정기청소란 무엇일까요?', '필요한 범위와 비용, 꾸준한 품질의 균형을 알아봅니다.'),
]


def redirect(path, target, note=''):
    d = os.path.join(OUT, path)
    os.makedirs(d, exist_ok=True)
    t = html.escape(target)
    with open(os.path.join(d, 'index.html'), 'w', encoding='utf-8') as f:
        f.write(f'<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="robots" content="noindex">'
                f'<meta http-equiv="refresh" content="0;url={t}"><link rel="canonical" href="{t}"><title>이동 중</title>'
                f'<script>location.replace({json.dumps(target)}+location.search+location.hash)</script></head>'
                f'<body><p>페이지가 이동했어요. <a href="{t}">여기를 눌러 이동</a>{html.escape(note)}</p></body></html>\n')


def build():
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, 'site.css'), 'w', encoding='utf-8').write(CSS.strip() + '\n')
    guides = load_guides()
    # 가이드 글
    for n, (title, lead, body) in guides.items():
        b = (f'<section class="hero"><div class="wrap"><p class="eyebrow">정기청소 가이드</p><h1>{html.escape(title)}</h1><p class="lead">{html.escape(lead)}</p></div></section>'
             + md_sections(body) + cta('../'))
        page(f'{n}', f'{title} — 크크디 정기청소 가이드', lead, b, 1)
    # 가이드 목록
    items = ''.join(f'<li><a href="../{n}/"><span class="n">{i+1:02d}</span><b>{html.escape(t)}</b><span>{html.escape(d)}</span></a></li>'
                    for i, (n, t, d) in enumerate(GUIDE_ORDER))
    page('26', '정기청소 가이드 — 크크디', '사업장 정기청소를 비교하고 선택할 때 필요한 기준을 정리했습니다.',
         f'<section class="hero"><div class="wrap"><p class="eyebrow">청소 가이드</p><h1>정기청소 가이드</h1><p class="lead">업체를 선택하기 전에 꼭 확인해 보세요.</p></div></section>'
         f'<section class="sec"><div class="wrap"><ul class="glist">{items}</ul></div></section>' + cta('../'), 1)
    # 정책
    for key, fn, title in (('privacy', 'privacy.md', '개인정보처리방침'), ('terms', 'terms.md', '이용약관')):
        p = os.path.join(SRC, fn)
        if os.path.exists(p):
            body = md_legal(open(p, encoding='utf-8').read())
            page(key, f'{title} — 크크디', f'크크디 {title}', f'<section class="sec legal"><div class="wrap">{body}</div></section>', 1)
    # 옛 주소 정리
    redirect('3', '../2/'); redirect('6', '../5/')
    redirect('22', '../'); redirect('51', '../'); redirect('55', '../56/'); redirect('Quote', '../50/')
    redirect('barunorder-privacy', 'https://barunorder.com/privacy')
    redirect('barunorder-support', 'https://barunorder.com/legal/support.html')
    redirect('barunorder-delete-account', 'https://barunorder.com/legal/delete-account.html')
    # 홈·문의폼은 기존 아임웹 디자인 원본(_build/original/)을 그대로 쓴다 — assemble_original.py
    open(os.path.join(OUT, '.nojekyll'), 'w').close()


HOME_FAQ = [
    ('청소업체는 어떻게 선별하나요?', '업체의 청소 전문성, 유사 공간 경험, 지역·일정, 요청 범위를 확인합니다. 청소 범위 대비 견적도 1차 검토해 적합한 2곳을 선별합니다.'),
    ('몇 개 업체가 연결되나요?', '조건에 맞는 업체 중 비교가 가능하도록 2곳을 선별해 연결합니다.'),
    ('견적 비교는 무료인가요?', '네. 입주/이사청소와 정기청소 모두 신청과 견적 비교는 무료입니다. 청소 비용은 선택한 업체에 별도로 지불합니다.'),
    ('견적은 어떻게 받나요?', '선별된 업체 2곳이 청소 조건 확인과 견적 안내를 위해 직접 연락드립니다.'),
    ('꼭 계약해야 하나요?', '아니요. 두 업체의 조건과 견적을 비교한 뒤 자유롭게 결정하시면 됩니다.'),
    ('정기청소 이용 업체는 제외할 수 있나요?', '업체명이나 연락처를 신청서에 남기면 해당 업체는 후보에서 제외합니다.'),
]


def build_home():
    faq = ''.join(f'<details><summary>{html.escape(q)}</summary><p>{html.escape(a)}</p></details>' for q, a in HOME_FAQ)
    body = (
        '<section class="hero"><div class="wrap"><p class="eyebrow">청소업체 비교·선별 전문 서비스</p>'
        '<h1>검증된 청소업체,<br>크크디가 골라드려요</h1>'
        '<p class="lead">공간의 조건과 특이사항까지 꼼꼼하게. 전문성과 가격을 따져, 최적 업체 2곳을 추천해요.</p>'
        '<div class="btns"><a class="btn" href="56/">집 입주/이사청소</a><a class="btn" href="50/">사업장 정기청소</a></div>'
        '<p style="margin-top:14px;font-size:15px;color:var(--t2)">약 1분 간편 신청 · 무료 견적 비교 · 계약 의무 없음</p></div></section>'
        + md_sections("""
:: 크크디를 선택하는 이유
## 청소업체 찾기, 왜 이렇게 복잡하고 불안할까요?
### 01 업체마다 반복하는 설명
평수·청소 범위·특이사항까지. 업체가 바뀔 때마다 같은 설명을 반복해야 합니다.
### 02 비교하기 어려운 견적
가격과 포함 범위가 달라 어떤 조건이 합리적인지 판단하기 어렵습니다.
### 03 검증하기 어려운 품질
광고만으로는 전문성과 실제 청소 경험을 알기 어렵습니다.
> 연락은 적게, 비교는 쉽게. 크크디가 먼저 비교하고 적합한 업체만 연결합니다.
:: 간편한 매칭 과정
## 복잡한 상담 없이 조건만 선택해 주세요
신청부터 업체 연결까지 필요한 과정만 남겼습니다.
- **1 · 공간 조건 입력 (약 1분)** 공간 유형, 지역, 평수와 희망 일정·주기를 알려주세요.
- **2 · 전국 업체 데이터 비교 (크크디 선별)** 업체의 전문성, 유사 공간 경험과 견적을 함께 검토합니다.
- **3 · 선별된 2곳 연결 (업체 직접 연락)** 선별된 업체 2곳이 청소 조건 확인과 견적 안내를 위해 연락드립니다.
:: 검증된 업체 매칭
## 아무 업체나 연결하지 않습니다
전문성부터 견적까지. 공간의 조건에 맞는지 먼저 확인합니다.
- **지역·일정 적합성** 방문 가능한 지역과 요청 일정 확인
- **전문성·청소 경험** 청소 전문성과 유사 공간의 작업 경험 확인
- **요청 범위 일치** 주기와 기본·추가 청소 범위를 함께 검토
- **견적 1차 검토** 청소 범위 대비 가격의 합리성을 검토
:: 청소 범위
## 청소 유형별로 주요 범위를 확인하세요
### 집 입주/이사청소
방·거실, 주방, 화장실, 창틀, 수납장, 베란다. 집의 상태에 따라 세부 청소 범위가 달라질 수 있습니다.
### 사업장 정기청소
기본 사업장 정기청소(바닥 청소, 일반쓰레기·재활용 배출, 기본 표면 청소)와 화장실 청소, 복도·계단 청소, 기타 요청사항. 사업장에 필요한 범위와 주기를 상담에서 조율할 수 있습니다.
> 기본 표면 청소는 선반 위·싱크대·세면대 등 손이 닿는 표면을 닦는 청소입니다. 포함 범위와 추가 비용은 업체별 견적에서 확인하세요.
""")
        + f'<section class="sec"><div class="wrap"><p class="kicker">궁금한 점</p><h2>자주 묻는 질문</h2>{faq}</div></section>'
        + '<section class="cta"><h2>무료 견적 비교</h2><p>비교 후 계약 여부는 자유롭게 결정하세요.</p>'
          '<div class="btns" style="justify-content:center"><a class="btn" href="56/">집 입주/이사청소</a><a class="btn sub" href="50/">사업장 정기청소</a></div></section>')
    page('', '크크디 | 청소업체 비교·선별 전문 서비스', '검증된 청소업체 2곳을 크크디가 골라드려요. 입주·이사청소와 사업장 정기청소 무료 견적 비교.', body, 0)


def build_forms():
    """문의폼 페이지: forms/*.html 조각을 감싸서 /50, /56 에 둔다 (조각이 없으면 준비 중 안내)."""
    for path, frag, title in (('50', 'form-50.html', '사업장 정기청소 무료 매칭 신청 — 크크디'),
                              ('56', 'form-56.html', '입주·이사청소 무료 매칭 신청 — 크크디')):
        p = os.path.join(SRC, 'forms', frag)
        body = open(p, encoding='utf-8').read() if os.path.exists(p) else \
            '<section class="sec"><div class="wrap"><h1>문의폼 준비 중</h1><p>새 문의폼을 연결하고 있어요.</p></div></section>'
        page(path, title, '조건만 입력하면 검증된 청소업체 2곳을 무료로 비교할 수 있어요.', body, 1)


def md_legal(t):
    out, in_list = [], False
    for line in t.strip().split('\n'):
        line = line.rstrip()
        if not line:
            if in_list: out.append('</ul>'); in_list = False
            continue
        if line.startswith('# '):
            out.append(f'<h1>{inline(line[2:])}</h1>')
        elif line.startswith('## '):
            out.append(f'<h2>{inline(line[3:])}</h2>')
        elif re.match(r'^(- |\d+\. )', line):
            if not in_list: out.append('<ul>'); in_list = True
            out.append(f'<li>{inline(re.sub(r"^(- |\d+\. )", "", line))}</li>')
        else:
            if in_list: out.append('</ul>'); in_list = False
            out.append(f'<p>{inline(line)}</p>')
    if in_list: out.append('</ul>')
    return ''.join(out)


if __name__ == '__main__':
    build()
    print('built', OUT)
