/* 정기청소를 접수한 고객에게 에어컨·가전 견적을 한 번만 묻는 카드 (시안, SKY 12/25). 번호·지역은 이미 받아서 무엇을 몇 대인지만 물어요.
   KKDAdd(넣을 곳, send): send(['천장형 에어컨 2대', …]) → Promise(true)면 신청 완료 */
(function(){
'use strict';
var ITEMS=['천장형 에어컨','스탠드 에어컨','벽걸이 에어컨','냉장고','세탁기'],MAX=30;
var CSS='#kkdrf .kad,.kas{color:#191F28;word-break:keep-all;text-align:left;box-sizing:border-box}#kkdrf .kad *,.kas *{box-sizing:border-box}'
+'#kkdrf .kad{display:flex;align-items:center;gap:14px;width:100%;background:#fff;border:0;border-radius:24px;padding:20px 22px;margin:0 0 12px;font-family:inherit;cursor:pointer;-webkit-tap-highlight-color:transparent}'
+'#kkdrf .kad svg{width:44px;height:44px;padding:10px;border-radius:14px;background:#F2F4F6;flex:none;fill:none;stroke:#4E5968;stroke-width:1.9;stroke-linecap:round;stroke-linejoin:round}'
+'#kkdrf .kad b{display:block;font-size:17px;font-weight:700;line-height:1.4}#kkdrf .kad small{display:block;font-size:14px;color:#6B7684;margin-top:2px;line-height:1.45}#kkdrf .kad i{margin-left:auto;font-style:normal;font-size:22px;color:#8B95A1}#kkdrf .kad.ok{cursor:default}'
+'.kadim{position:fixed;inset:0;background:rgba(0,0,0,.45);z-index:1000}'
+'.kas{position:fixed;left:0;right:0;bottom:0;max-width:520px;margin:0 auto;z-index:1001;background:#fff;border-radius:24px 24px 0 0;padding:28px 22px calc(20px + env(safe-area-inset-bottom));max-height:92vh;overflow-y:auto;font-family:Pretendard,-apple-system,BlinkMacSystemFont,"Apple SD Gothic Neo","Malgun Gothic",sans-serif;animation:kasUp .28s cubic-bezier(.2,.8,.2,1)}'
+'@keyframes kasUp{from{transform:translateY(100%)}to{transform:none}}@media (prefers-reduced-motion:reduce){.kas{animation:none}}'
+'.kas h2{font-size:22px;font-weight:700;letter-spacing:-.5px;line-height:1.4;margin:0 0 16px}.kas button{font-family:inherit;border:0;cursor:pointer;color:inherit;-webkit-tap-highlight-color:transparent}'
+'.kas .r{display:flex;align-items:center;height:60px;margin-top:8px;border-radius:16px;background:#F2F4F6}.kas .r .n{flex:1;height:100%;padding:0 18px;background:none;font-size:17px;font-weight:600;text-align:left}'
+'.kas .r .s{display:none;align-items:center;padding-right:8px}.kas .r.on{background:#333D4B}.kas .r.on .n{color:#fff}.kas .r.on .s{display:flex}'
+'.kas .s button{width:44px;height:44px;border-radius:12px;background:rgba(255,255,255,.14);color:#fff;font-size:22px;line-height:1;padding:0}.kas .s b{min-width:52px;text-align:center;color:#fff;font-size:17px}'
+'.kas .go{display:block;width:100%;height:56px;border-radius:16px;background:#FF5A1F;color:#fff;font-size:17px;font-weight:700;margin-top:20px}.kas .go[disabled]{background:#E5E8EB;color:#8B95A1;cursor:default}'
+'.kas p{margin:12px 0 0;text-align:center;font-size:13px;color:#6B7684;line-height:1.5}.kas .m{background:none;padding:8px 4px;margin:-8px 0;font-size:13px;color:#6B7684;text-decoration:underline}'
+'.kas .t{background:#F2F4F6;border-radius:12px;padding:14px 16px;margin-top:10px;font-size:12px;line-height:1.6;color:#4E5968}.kas .er{color:#F04452}';
var ICON='<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="2.5" y="4" width="19" height="8.5" rx="2.2"/><path d="M6.5 9h11M7.5 16c0 2-2 2-2 4M12 16v4M16.5 16c0 2 2 2 2 4"/></svg>',
 DONE='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>';
function e(t,c,x){var n=document.createElement(t);if(c)n.className=c;if(x!=null)n.textContent=x;if(t==='button')n.type='button';return n;}
window.KKDAdd=function(box,send){
 if(!document.getElementById('kadcss')){var st=e('style');st.id='kadcss';st.textContent=CSS;document.head.appendChild(st);}
 var v={},card=e('button','kad');card.innerHTML=ICON+'<span><b>에어컨·가전도 청소할까요?</b><small>번호는 다시 안 적어도 돼요</small></span><i>›</i>';box.appendChild(card);
 function list(){return ITEMS.filter(function(n){return v[n];}).map(function(n){return n+' '+v[n]+'대';});}
 card.onclick=function(){
  var dim=e('div','kadim'),sh=e('div','kas'),busy=false;sh.setAttribute('role','dialog');sh.setAttribute('aria-label','에어컨·가전 견적');
  function close(){if(busy)return;dim.remove();sh.remove();document.removeEventListener('keydown',key);card.focus();}
  function key(x){if(x.key==='Escape')close();}
  dim.onclick=close;document.addEventListener('keydown',key);
  sh.appendChild(e('h2','','무엇을 청소할까요?'));
  var go=e('button','go'),er=e('p','er');er.hidden=true;
  function sync(){var ok=list().length>0;go.disabled=!ok;go.textContent=ok?'동의하고 에어컨·가전 견적 받기':'청소할 것을 골라 주세요';}
  ITEMS.forEach(function(n){var r=e('div','r'),nm=e('button','n',n),s=e('div','s'),m=e('button','','−'),c=e('b'),p=e('button','','+');
   m.setAttribute('aria-label',n+' 한 대 빼기');p.setAttribute('aria-label',n+' 한 대 더하기');
   function put(x){if(busy)return;v[n]=Math.max(0,Math.min(MAX,x));r.classList.toggle('on',v[n]>0);nm.setAttribute('aria-pressed',v[n]>0);c.textContent=v[n]+'대';sync();}
   nm.onclick=function(){put(v[n]?0:1);};m.onclick=function(){put(v[n]-1);};p.onclick=function(){put(v[n]+1);};
   s.appendChild(m);s.appendChild(c);s.appendChild(p);r.appendChild(nm);r.appendChild(s);sh.appendChild(r);put(v[n]||0);});
  sh.appendChild(go);sh.appendChild(er);
  var q=e('p','','에어컨·가전 업체 최대 2곳에 전달돼요 '),mo=e('button','m','보기'),tx=e('div','t');q.appendChild(mo);sh.appendChild(q);tx.hidden=true;
  tx.innerHTML='<b>제공받는 자</b> 크크디가 안내하는 에어컨·가전 청소업체 최대 2곳<br><b>제공 항목</b> 사업장명, 휴대폰 번호, 사업장 유형, 면적, 지역, 청소할 에어컨·가전<br><b>제공 목적</b> 견적 상담<br><b>보유 기간</b> 견적 상담 목적을 달성할 때까지<br><b>동의 거부</b> 거부할 수 있어요. 그래도 정기청소 문의는 그대로 진행돼요.';sh.appendChild(tx);
  mo.onclick=function(){tx.hidden=!tx.hidden;};
  go.onclick=function(){if(busy)return;busy=true;er.hidden=true;go.disabled=true;go.textContent='신청하는 중…';
   Promise.resolve(send(list())).catch(function(){return false;}).then(function(ok){busy=false;if(ok!==true){er.hidden=false;er.textContent='신청하지 못했어요. 한 번 더 눌러 주세요';sync();return;}
    close();var d=e('div','kad ok');d.innerHTML=DONE+'<span><b>에어컨·가전도 신청했어요</b><small></small></span>';d.querySelector('small').textContent=list().join(', ');card.replaceWith(d);});};
  document.body.appendChild(dim);document.body.appendChild(sh);};
};
})();
