/* 크크디 블로그 글 움직임: 읽은 만큼 차는 줄, 카드 안 줄이 하나씩, 숫자 올라가기, 체크 표시 */
(function(){
var art=document.querySelector('.ccd-article');if(!art)return;
var d=document,css=d.createElement('style');
css.textContent='.kb-bar{position:fixed;left:0;right:0;top:0;height:3px;z-index:60;background:#191f28;transform:scaleX(0);transform-origin:left;pointer-events:none}'
+'.kb-row{transition:opacity .5s ease,transform .5s cubic-bezier(.2,.8,.2,1)}.kb-row.kb-wait{opacity:0;transform:translateY(12px)}'
+'.ccd-cta-btn{transition:transform .15s ease}.ccd-cta-btn:active{transform:scale(.97)}';
d.head.appendChild(css);
var bar=d.createElement('div');bar.className='kb-bar';bar.setAttribute('aria-hidden','true');d.body.appendChild(bar);
var f=0;function paint(){f=0;var r=art.getBoundingClientRect(),len=r.top+scrollY+r.height-innerHeight;bar.style.transform='scaleX('+(len>0?Math.min(1,Math.max(0,scrollY/len)):0)+')';}
addEventListener('scroll',function(){if(!f)f=requestAnimationFrame(paint);},{passive:true});
if(!('IntersectionObserver' in window)||matchMedia('(prefers-reduced-motion: reduce)').matches)return;
function count(el){var m=/^(약 )?(\d{1,3})(%|건|곳)$/.exec(el.textContent.trim());if(!m||+m[2]<5)return;
 var end=+m[2],full=el.textContent,t0=0;
 function tick(t){t0=t0||t;var p=Math.min(1,(t-t0)/700),e=1-Math.pow(1-p,3);el.textContent=p<1?(m[1]||'')+Math.round(end*e)+m[3]:full;if(p<1)requestAnimationFrame(tick);}
 requestAnimationFrame(tick);}
var io=new IntersectionObserver(function(es){var n=0;es.forEach(function(e){
 if(!e.isIntersecting&&e.boundingClientRect.top>0)return;
 var el=e.target;io.unobserve(el);
 setTimeout(function(){el.classList.remove('kb-wait');el.querySelectorAll('span').forEach(count);},e.isIntersecting?90*n++:0);});},{rootMargin:'0px 0px -10% 0px'});
art.querySelectorAll('.ccd-body > div > div:not(:empty) > div, .ccd-body > div > div > strong').forEach(function(x){
 var el=x.tagName==='STRONG'?x.parentNode:x;
 if(el.classList.contains('kb-row')||el.getBoundingClientRect().top<innerHeight)return;
 el.classList.add('kb-row','kb-wait');io.observe(el);});
art.querySelectorAll('.ccd-body > div > p').forEach(function(el){
 if(!/^\d+\. /.test(el.textContent)||el.getBoundingClientRect().top<innerHeight)return;
 el.classList.add('kb-row','kb-wait');io.observe(el);});
})();
