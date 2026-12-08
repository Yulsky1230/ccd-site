/* 크크디 사이트 공통: 부드러운 이동 + 간단한 등장 애니메이션 */
(function(){
var reduce=window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches;
document.documentElement.style.scrollBehavior='smooth';
function go(el,off){var r=el.getBoundingClientRect();window.scrollTo({top:window.scrollY+r.top-(off||84),behavior:reduce?'auto':'smooth'});}
if(!reduce&&'IntersectionObserver' in window){
 var css=document.createElement('style');css.textContent='.ccd-rv{opacity:0;transform:translateY(16px);transition:opacity .55s ease,transform .55s ease}.ccd-rv.ccd-in{opacity:1;transform:none}';document.head.appendChild(css);
 var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('ccd-in');io.unobserve(e.target);}});},{rootMargin:'0px 0px -8% 0px'});
 var sel='[id^="ccd-"] section, [id^="ccd-"] h2, .ccd-svc section, .ccd-body > div, .ccd-hero, .blist li';
 document.querySelectorAll(sel).forEach(function(el){
  if(el.closest('form,#kkdrf,[id^="kf"],.ccd-guide-card,.ccd-logo-marquee'))return;
  if(el.getBoundingClientRect().top<window.innerHeight)return;
  var cs=getComputedStyle(el);if(cs.position==='fixed'||cs.position==='sticky')return;
  el.classList.add('ccd-rv');io.observe(el);});
}
/* 단계형 질문: 선택하면 다음 질문으로 화면 이동 */
document.addEventListener('change',function(e){
 var t=e.target;if(!t||!t.closest)return;var fs=t.closest('fieldset');if(!fs)return;
 if(t.type!=='radio'&&t.tagName!=='SELECT')return;
 setTimeout(function(){var n=fs.nextElementSibling;while(n&&(n.tagName!=='FIELDSET'||n.offsetParent===null))n=n.nextElementSibling;
  if(!n)return;var r=n.getBoundingClientRect();if(r.top>window.innerHeight*0.45||r.top<60)go(n,96);},180);
},true);
})();
