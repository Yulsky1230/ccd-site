"""청소 가이드 목록(/26) — 트렌디한 카드형 디자인 (원본 대신 사용)"""
import html
GUIDES = [
 (1,'관리 기준','사업장 정기청소란?','한 번의 청소가 아닌 꾸준한 유지 관리의 개념을 알아봅니다.'),
 (2,'비용·견적','왜 평수별 예상 견적을 파악할까요?','정기청소 견적을 합리적으로 비교하는 기준을 확인합니다.'),
 (4,'관리 기준','왜 바닥 청소가 중요할까요?','공간의 첫인상을 좌우하는 바닥 관리 기준을 확인합니다.'),
 (5,'관리 기준','같은 평수인데 왜 청소 방법은 다를까요?','업종과 이용 환경에 따라 달라지는 청소 기준을 알아봅니다.'),
 (7,'업체 선택','정기청소 업체의 품질은 어떻게 확인할까요?','작업 기준과 요청사항 관리, 인수인계 체계를 확인합니다.'),
 (8,'업체 선택','크크디는 왜 운영 데이터를 함께 볼까요?','경력뿐 아니라 업종과 규모 등 실제 수행 조건을 비교합니다.'),
 (9,'업체 선택','정기청소 업체 매칭은 어떻게 진행될까요?','조건 입력부터 업체 2곳의 견적 확인까지 안내합니다.'),
 (10,'업체 선택','업체를 고를 때 왜 지속성이 중요할까요?','시간이 지나도 품질을 유지할 수 있는 업체의 기준을 알아봅니다.'),
 (11,'비용·견적','정기청소 비용은 어떻게 합리적으로 비교할까요?','횟수와 범위가 같은 조건에서 견적을 비교하는 방법입니다.'),
 (12,'업체 선택','어떤 사업장이 크크디와 잘 맞을까요?','크크디 매칭을 활용하기 적합한 사업장 조건을 확인합니다.'),
 (13,'관리 기준','정기청소를 시작하기 가장 좋은 시점은?','신규 오픈과 이전, 기존 업체 변경 시점을 알아봅니다.'),
 (14,'관리 기준','정기청소를 맡기면 무엇이 달라질까요?','청결 상태와 직원·관리자의 업무 부담 변화를 확인합니다.'),
 (15,'업체 선택','크크디가 생각하는 좋은 정기청소란?','필요한 범위와 비용, 꾸준한 품질의 균형을 알아봅니다.'),
]
CSS = """
#gx{--o:#FF5A1F;--o2:#FF5A1F;--ink:#191F28;--t2:#4E5968;--t3:#8B95A1;--ln:#EEF0F3;max-width:1080px;margin:0 auto;padding:28px 20px 120px;font-family:Pretendard,-apple-system,sans-serif;color:var(--ink);word-break:keep-all}
#gx *{box-sizing:border-box}
#gx .hero{position:relative;border-radius:28px;padding:56px 48px 48px;background:#F9FAFB}
#gx .badge{display:inline-block;color:var(--o);font-weight:700;font-size:15px}
#gx h1{position:relative;font-size:44px;line-height:1.25;letter-spacing:-.05em;margin:18px 0 14px;font-weight:850}
#gx h1 em{font-style:normal;color:var(--o)}
#gx .lead{position:relative;color:var(--t2);font-size:18px;line-height:1.7;margin:0;max-width:560px}
#gx .stats{position:relative;display:flex;gap:10px;flex-wrap:wrap;margin-top:24px}
#gx .stats span{background:#fff;border:1px solid var(--ln);border-radius:14px;padding:10px 14px;font-size:14px;font-weight:700;color:var(--t2)}
#gx .stats b{color:var(--o)}
#gx .chips{position:sticky;top:60px;z-index:5;display:flex;gap:8px;overflow-x:auto;scrollbar-width:none;padding:18px 2px;margin-top:8px;background:linear-gradient(#fff 75%,rgba(255,255,255,0))}
#gx .chips::-webkit-scrollbar{display:none}
#gx .chips button{flex:none;border:1px solid var(--ln);background:#fff;color:var(--t2);font:inherit;font-size:15px;font-weight:700;padding:10px 18px;border-radius:99px;cursor:pointer;transition:all .18s}
#gx .chips button.on{background:var(--o);border-color:var(--o);color:#fff}
#gx .grid{display:grid;grid-template-columns:repeat(2,1fr);gap:16px}
#gx .card{position:relative;display:flex;flex-direction:column;gap:10px;text-decoration:none;color:inherit;background:#fff;border:1px solid var(--ln);border-radius:24px;padding:26px 24px 24px;min-height:190px;box-shadow:0 2px 0 rgba(0,0,0,.02);transition:transform .22s cubic-bezier(.2,.8,.2,1),box-shadow .22s,border-color .22s,opacity .4s}
#gx .card:hover{transform:translateY(-4px);box-shadow:0 18px 40px rgba(25,31,40,.08);border-color:#FFD3BF}
#gx .card .top{display:flex;align-items:center;justify-content:space-between}
#gx .num{font-size:13px;font-weight:850;color:var(--o);background:#FFF1EA;border-radius:10px;padding:6px 10px}
#gx .cat{font-size:13px;color:var(--t3);font-weight:700}
#gx .card h2{font-size:20px;line-height:1.45;letter-spacing:-.03em;margin:6px 0 0;font-weight:800}
#gx .card p{margin:0;color:var(--t2);font-size:15px;line-height:1.6}
#gx .go{margin-top:auto;display:inline-flex;align-items:center;gap:6px;font-size:14px;font-weight:800;color:var(--o)}
#gx .go i{font-style:normal;transition:transform .2s}
#gx .card:hover .go i{transform:translateX(4px)}
#gx .card.hide{display:none}
#gx .cta{margin-top:40px;border-radius:28px;padding:40px 32px;background:var(--ink);color:#fff;display:flex;align-items:center;justify-content:space-between;gap:20px;flex-wrap:wrap}
#gx .cta h3{margin:0 0 6px;font-size:24px;letter-spacing:-.03em}
#gx .cta p{margin:0;color:#B0B8C1}
#gx .btn{display:inline-flex;align-items:center;gap:8px;background:var(--o);color:#fff;text-decoration:none;font-weight:800;font-size:16px;padding:16px 24px;border-radius:16px;transition:transform .15s,background .15s}
#gx .btn:hover{background:#E8470F;transform:translateY(-2px)}
#gx .fab{position:fixed;left:50%;bottom:18px;transform:translateX(-50%);z-index:20;box-shadow:0 12px 30px rgba(255,90,31,.35)}
@media(max-width:720px){#gx{padding:14px 14px 110px}#gx .hero{padding:36px 22px 30px;border-radius:22px}#gx h1{font-size:31px}#gx .lead{font-size:16px}#gx .grid{grid-template-columns:1fr;gap:12px}#gx .card{min-height:0;padding:22px 20px}#gx .card h2{font-size:18px}#gx .cta{padding:30px 22px}}
"""
JS = """(function(){var r=document.getElementById('gx');var bs=r.querySelectorAll('.chips button'),cs=r.querySelectorAll('.card');
bs.forEach(function(b){b.onclick=function(){bs.forEach(function(x){x.classList.toggle('on',x===b);});var c=b.dataset.c;
cs.forEach(function(k){k.classList.toggle('hide',c!=='all'&&k.dataset.c!==c);});var g=r.querySelector('.grid');var y=g.getBoundingClientRect().top+window.scrollY-80;if(window.scrollY>y)window.scrollTo({top:y,behavior:'smooth'});};});})();"""

DOCK = """<style>/* 홈 화면과 같은 견적 버튼 두 개 */
.kkd-dock{position:fixed;z-index:99;left:50%;bottom:24px;transform:translateX(-50%);box-sizing:border-box;width:min(520px,calc(100% - 32px));padding:12px;border:1px solid #ece8e5;border-radius:20px;background:#fff;box-shadow:0 8px 32px #0002}
.kkd-dock p{margin:0 0 9px;color:#343434;font-size:13px;font-weight:800;line-height:1.4;text-align:center}
.kkd-dock div{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}
.kkd-dock a{display:flex;align-items:center;justify-content:center;box-sizing:border-box;min-height:54px;padding:12px 8px;border-radius:12px;background:#FF5A1F;color:#fff!important;font-size:16px!important;font-weight:800!important;line-height:1.4;text-align:center;text-decoration:none!important}
.ccd-foot{padding-bottom:150px!important}
@media(max-width:600px){.kkd-dock{bottom:calc(10px + env(safe-area-inset-bottom,0px));width:calc(100% - 20px);padding:10px;border-radius:17px}.kkd-dock div{gap:8px}.kkd-dock a{font-size:14px!important;min-height:52px}}</style><nav class="kkd-dock" aria-label="무료 견적 비교 신청"><p>무료 견적 비교</p><div><a href="../57/">사업장 오픈 전 청소</a><a href="../50/">사업장 정기청소</a></div></nav>"""

def body():
    cats = ['전체'] + sorted({g[1] for g in GUIDES}, key=['관리 기준','비용·견적','업체 선택'].index)
    chips = ''.join(f'<button type="button" data-c="{"all" if c=="전체" else html.escape(c)}"{" class=\"on\"" if c=="전체" else ""}>{c}</button>' for c in cats)
    cards = ''.join(f'<a class="card" data-c="{html.escape(c)}" href="../{n}/"><div class="top"><span class="num">{i+1:02d}</span><span class="cat">{html.escape(c)}</span></div>'
                    f'<h2>{html.escape(t)}</h2><p>{html.escape(d)}</p><span class="go">읽어보기 <i>→</i></span></a>' for i,(n,c,t,d) in enumerate(GUIDES))
    return (f'<style>{CSS}</style><div id="gx"><section class="hero"><span class="badge">크크디 정기청소 가이드</span>'
            f'<h1>업체를 고르기 전에<br><em>꼭 알아둘 기준</em></h1><p class="lead">비용부터 작업 범위와 품질까지, 정기청소 업체를 비교할 때 필요한 내용만 짧게 정리했어요.</p>'
            f'<div class="stats"><span>가이드 <b>{len(GUIDES)}</b>편</span><span>읽는 데 <b>3분</b></span><span>무료 매칭 <b>2곳</b></span></div></section>'
            f'<nav class="chips">{chips}</nav><div class="grid">{cards}</div>'
            f'{DOCK}</div>'
            f'<script>{JS}</script>')
