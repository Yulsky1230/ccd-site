#!/usr/bin/env python3
"""아임웹 원본 디자인(코드 블록)을 정적 페이지로 조립한다.
원본 덤프: _build/original/home.html, f56.html, guides-blog.txt
"""
import os, re, html

B = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(B)
ORIG = os.path.join(B, 'original')
DESC = '사업장 정기 청소부터 입주 청소까지. 크크디에서 내 공간과 일정, 청소 조건에 맞는 전문 업체를 만나고 견적을 비교해보세요'
FONT = '<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css">'
BASE_CSS = ('html,body{margin:0;padding:0}body{font-family:Pretendard,-apple-system,BlinkMacSystemFont,"Apple SD Gothic Neo","Malgun Gothic",sans-serif;color:#191f28}'
            '.ccd-top{position:sticky;top:0;z-index:50;display:flex;align-items:center;justify-content:space-between;max-width:none;margin:0;height:60px;padding:0 max(20px,calc((100% - 1100px)/2));background:rgba(255,255,255,.88);-webkit-backdrop-filter:saturate(180%) blur(12px);backdrop-filter:saturate(180%) blur(12px);border-bottom:1px solid #F2F4F6}'
            '.ccd-top nav{display:flex;gap:2px}.ccd-top a{text-decoration:none;color:#4E5968;font-size:15px;font-weight:500;padding:8px 12px;border-radius:8px;transition:background .15s}.ccd-top nav a:hover{background:#F2F4F6;color:#191F28}.ccd-top .lg{white-space:nowrap;flex-shrink:0;color:#191F28;font-weight:900;font-size:23px;letter-spacing:-1.5px;padding:0}.ccd-top .lg i{font-style:normal;color:#FF5A1F}'
            '.ccd-foot{background:#f2f4f6;color:#8b95a1;font-size:13px;line-height:1.7;padding:26px 20px 90px}.ccd-foot .in{max-width:1100px;margin:0 auto}.ccd-foot a{color:#4e5968;margin-right:12px}'
            '.post{max-width:760px;margin:0 auto;padding:10px 20px 40px;line-height:1.8;font-size:16.5px;word-break:keep-all}.post img{max-width:100%;height:auto}.post h1,.post h2,.post h3{line-height:1.4}'
            '.post .board_summary,.post .btn-gruop-wrap,.post .tools,.post .board_tit{display:none!important}.post table{border-collapse:collapse;width:100%}.post td,.post th{border:1px solid #e5e8eb;padding:8px}'
            '.blist{max-width:760px;margin:0 auto;padding:10px 20px 40px;list-style:none}.blist a{display:block;text-decoration:none;color:#191f28;padding:18px 0;border-bottom:1px solid #e5e8eb}'
            '.blist small{color:#ff5a1f;font-weight:700;display:block}.blist b{font-size:17px}'
            '.blist{max-width:1120px;display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));gap:20px}.blist li{display:flex;margin:0;padding:0}.blist li a{flex:1;box-sizing:border-box;border:1px solid #e7e3e0;border-radius:22px;padding:24px;box-shadow:0 7px 24px rgba(39,33,30,.04)}')


def rel(s, depth):
    pre = '../' * depth or './'
    def fix(m):
        attr, path = m.group(1), m.group(2)
        path = {'?mode=policy': 'terms/', '?mode=privacy': 'privacy/'}.get(path, path)
        if path and not path.startswith('?') and '.' not in path.split('/')[-1] and not path.endswith('/') and '?' not in path and '#' not in path:
            path += '/'
        return f'{attr}="{pre}{path}"'
    s = re.sub(r'(href|action)="/(?!/)([^"]*)"', fix, s)
    return s


def split_parts(txt):
    styles = re.findall(r'<style>.*?</style>', txt, re.S)
    scripts = re.findall(r'<script>.*?</script>', txt, re.S)
    widgets = re.findall(r'<!--WIDGET-->\n(.*?)(?=\n\n<!--|\n\n<script>|\n\n<style>|\Z)', txt, re.S)
    board = re.search(r'<!--BOARD-->\n(.*?)(?=\n\n<!--|\n\n<script>|\n\n<style>|\Z)', txt, re.S)
    for x in scripts:
        widgets = [w.replace(x, '') for w in widgets]
    return styles, scripts, widgets, (board.group(1) if board else '')


def doc(title, styles, body, scripts, depth, top=True):
    r = '../' * depth or './'
    nav = '' if top == 'form' else f'<nav><a href="{r}26/">청소 가이드</a><a href="{r}blog/">블로그</a></nav>'
    topbar = (f'<header class="ccd-top"><a class="lg" href="{r}">크크디<i>.</i></a>' + nav + '</header>' if top else '')
    foot = (f'<footer class="ccd-foot"><div class="in"><a href="{r}privacy/">개인정보처리방침</a><a href="{r}terms/">이용약관</a><a href="https://pf.kakao.com/_bxdDCn">카카오톡 문의</a><br>'
            '크크디 컴퍼니 · 대표 박혜율 · 사업자등록번호 102-59-00833 · 경기도 남양주시 경춘로 490, 9074호 · ccd240821@gmail.com</div></footer>')
    return ('<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{html.escape(title)}</title><meta name="description" content="{DESC}"><meta property="og:title" content="{html.escape(title)}">'
            f'<meta property="og:description" content="{DESC}"><meta name="theme-color" content="#fe5417">{FONT}<style>{BASE_CSS}</style>'
            + '\n'.join(styles) + '</head><body>\n' + topbar + rel(body, depth) + foot + '\n' + rel('\n'.join(scripts), depth) + '\n<script>' + ENH + '</script>\n</body></html>\n')


COLOR_FIX = [(r'#f15f2a', '#FF5A1F'), (r'rgb\(241, ?95, ?42\)', '#FF5A1F'), (r'rgb\(232, ?91, ?39\)', '#FF5A1F'), (r'#e85b27', '#FF5A1F'),
             (r'#fe5417', '#FF5A1F'), (r'#dc4f1d', '#E8470F'), (r'#e94e13', '#E8470F'), (r'rgb\(220, ?79, ?29\)', '#E8470F')]


_LG = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'icon.svg'), encoding='utf-8').read().strip()
LOGO_SVG = _LG.replace('<svg ', '<svg class="lgi" aria-hidden="true" ', 1)
HOME_LOGO = '<span style="white-space:nowrap;font-size:23px;font-weight:900;letter-spacing:-1.5px;color:#191F28">크크디<i style="font-style:normal;color:#FF5A1F">.</i></span>'


# 입주청소: 광고 시작 전까지 홈에서 숨김 (/56 페이지와 폼 원본은 그대로 보관). 다시 켜려면 True
MOVE_IN_ON = False


def hide_move_in(h):
    n0 = len(h)
    h = h.replace('<a href="/56">집 입주/이사청소</a>\n', '').replace('<a href="/56/">집 입주/이사청소</a>\n', '')
    h = re.sub(r'<a href="[^"]*56/?">집 입주/이사청소</a>\s*', '', h)
    h = re.sub(r'<button type="button" id="ccd-tab-move"[^>]*>[^<]*</button>\s*', '', h)
    h = re.sub(r'<div id="ccd-scope-move" role="tabpanel"[\s\S]*?(?=<div id="ccd-scope-regular")', '', h)
    h = h.replace('id="ccd-tab-regular" role="tab" aria-selected="false" aria-controls="ccd-scope-regular" tabindex="-1"',
                  'id="ccd-tab-regular" role="tab" aria-selected="true" aria-controls="ccd-scope-regular"')
    h = h.replace('aria-labelledby="ccd-tab-regular" hidden=""', 'aria-labelledby="ccd-tab-regular"')
    assert len(h) < n0
    return h


def write(path, content):
    content = content.replace('<a class="ks-brand"', '<a class="ks-brand" style="text-decoration:none"')
    content = re.sub(r'<span class="ks-logo-window"><img class="ks-logo-original"[^>]+></span>', lambda m: HOME_LOGO, content)
    for a, b in COLOR_FIX:
        content = re.sub(a, b, content, flags=re.I)
    d = os.path.join(OUT, path)
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(content)


ENH = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'enhance.js'), encoding='utf-8').read()
EXTRA = {}
def load_extra():
    t = open(os.path.join(ORIG, 'extra-css.txt'), encoding='utf-8').read()
    for pg in t.split('@@@@@@'):
        m = re.search(r'@@@PAGE (\S+)\n?(.*)', pg.strip(), re.S)
        if m and m.group(2).strip():
            EXTRA[m.group(1)] = '<style>' + m.group(2) + '</style>'


def main():
    load_extra()
    # 홈(자체 헤더 포함), 입주·이사 문의
    for fn, path, title, top in (('home.html', '', '크크디 | 청소업체 비교·선별 전문 서비스', False),
                                 ('f56.html', '56', '입주·이사청소 무료 견적 비교 — 크크디', 'form')):
        t = open(os.path.join(ORIG, fn), encoding='utf-8').read()
        st, sc, w, _ = split_parts(t)
        sc = [x.replace("root.scrollIntoView({behavior:'auto'", "root.scrollIntoView({behavior:'smooth'") for x in sc]
        body = '\n'.join(w)
        if path == '' and not MOVE_IN_ON:
            body = hide_move_in(body)
            st = st + ['<style>.ccd-inquiry-links{grid-template-columns:1fr!important}</style>']
        write(path, doc(title, st, body, sc, 1 if path else 0, top))
    # 가이드·블로그
    t = open(os.path.join(ORIG, 'guides-blog.txt'), encoding='utf-8').read()
    posts = []
    for pg in t.split('@@@@@@'):
        m = re.search(r'@@@PAGE (\S+) @@@TITLE (.*)', pg)
        p, title = m.group(1), m.group(2).strip()
        st, sc, w, board = split_parts(pg)
        if p in EXTRA: st = st + [EXTRA[p]]
        if p.startswith('/blog/?'):
            idx = re.search(r'idx=(\d+)', p).group(1)
            ptitle = title.split(' : ')[0]
            posts.append((idx, ptitle))
            body = '\n'.join(w[:1]) + f'<article class="post">{board}</article>'
            write(f'blog/{idx}', doc(f'{ptitle} — 크크디 블로그', st, body, sc, 2))
        elif p == '/blog':
            blog = (st, sc, w)
        else:
            n = p.strip('/')
            write(n, doc('정기청소 가이드 — 크크디' if n == '26' else f'정기청소 가이드 {n} — 크크디', st, '\n'.join(w), sc, 1))
    st, sc, w = blog
    lst = '<ul class="blist">' + ''.join(f'<li><a href="./{i}/"><small>정기청소 가이드</small><b>{html.escape(tt)}</b></a></li>' for i, tt in posts) + '</ul>'
    redirect_js = ("<script>(function(){var m=location.search.match(/[?&]idx=(\\d+)/);if(m&&/bmode=view/.test(location.search))location.replace('./'+m[1]+'/');})()</script>")
    write('blog', doc('블로그 — 크크디', st, '\n'.join(w) + lst, sc + [redirect_js], 1))
    # 청소 가이드 목록: 새 카드형 디자인
    import importlib.util
    spec = importlib.util.spec_from_file_location('gi', os.path.join(B, 'guide_index.py')); gi = importlib.util.module_from_spec(spec); spec.loader.exec_module(gi)
    write('26', doc('정기청소 가이드 — 크크디', [], gi.body(), [], 1))
    # 정기청소 문의: 최종 확정한 v2 폼 (문자 인증, 동의 분리)
    f50 = open(os.path.join(B, 'forms', 'form-50.html'), encoding='utf-8').read()
    write('50', doc('사업장 정기청소 무료 견적 비교 — 크크디', [], '<div style="background:#F2F4F6">' + f50 + '</div>', [], 1, 'form'))
    print('assembled', len(posts), 'posts')


if __name__ == '__main__':
    main()
