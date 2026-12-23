"""모든 페이지 <head> 맨 앞에 메타 픽셀(PageView)과 GA4 태그를 넣는다. 여러 번 실행해도 한 번만 들어간다.
build.py 등으로 페이지를 다시 만든 뒤에는 꼭 `python3 _build/inject_tags.py` 를 실행할 것."""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MARK = '<!-- kkd-tags -->'
TAGS = (MARK +
 "<script async src=\"https://www.googletagmanager.com/gtag/js?id=G-Q856G55G5J\"></script>"
 "<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}gtag('js',new Date());gtag('config','G-Q856G55G5J');</script>"
 "<script>!function(f,b,e,v,n,t,s){if(f.fbq)return;n=f.fbq=function(){n.callMethod?n.callMethod.apply(n,arguments):n.queue.push(arguments)};"
 "if(!f._fbq)f._fbq=n;n.push=n;n.loaded=!0;n.version='2.0';n.queue=[];t=b.createElement(e);t.async=!0;t.src=v;"
 "s=b.getElementsByTagName(e)[0];s.parentNode.insertBefore(t,s)}(window,document,'script','https://connect.facebook.net/en_US/fbevents.js');"
 "fbq('init','975252447299783');fbq('track','PageView');</script>"
 "<noscript><img height=\"1\" width=\"1\" style=\"display:none\" src=\"https://www.facebook.com/tr?id=975252447299783&ev=PageView&noscript=1\"></noscript>")
# 사이트에 처음 들어온 출처를 같은 탭 안에 기억 → 문의폼 kkdRef()가 UTM 없는 접수에만 함께 저장 (2026-12-23)
# 문의폼(50 계열)은 스스로 처리하므로 넣지 않는다. 옛 주소 이동 페이지에는 넣는다.
REF_MARK = '<!-- kkd-ref -->'
REF = (REF_MARK +
 "<script>(function(){try{var K='kkd_ref';if(sessionStorage.getItem(K)!==null)return;var r=document.referrer||'';"
 "if(r){var u=new URL(r);if(u.host===location.host)return;r=u.host+u.pathname+(/google|naver|daum|bing/.test(u.host)?u.search:'');}"
 "else if(/[?&]fbclid=/.test(location.search))r='facebook(fbclid)';"
 "sessionStorage.setItem(K,('ref:'+(r||'direct')).slice(0,150));}catch(e){}})();</script>")
REF_SKIP = ('barunorder-privacy', 'barunorder-support', 'barunorder-delete-account', '50', '50f', '50n', '50t', '50x', 'm', 'vt3', '56t')
# 통계 태그를 넣지 않는 곳: 시험·비공개 페이지와 바른오더 안내 페이지
TAG_SKIP = ('50n', '50t', '50x', 'm', 'vt3', '56t', 'barunorder-privacy', 'barunorder-support', 'barunorder-delete-account')
n = 0
for d, dirs, files in os.walk(ROOT):
    dirs[:] = [x for x in dirs if not x.startswith(('.', '_'))]
    for fn in files:
        if not fn.endswith('.html') or fn.startswith('google'):
            continue
        p = os.path.join(d, fn)
        s = open(p, encoding='utf-8').read()
        top = os.path.relpath(p, ROOT).split(os.sep)[0]
        moved = 'location.replace(' in s[:2000]
        if REF_MARK not in s and '<head>' in s and top not in REF_SKIP and (MARK in s or moved):
            s = s.replace('<head>', '<head>' + REF, 1)
            open(p, 'w', encoding='utf-8').write(s)
        if top in TAG_SKIP or MARK in s or '<head>' not in s or 'location.replace(' in s[:2000]:
            continue
        open(p, 'w', encoding='utf-8').write(s.replace('<head>', '<head>' + TAGS, 1))
        n += 1
print('tagged', n)
