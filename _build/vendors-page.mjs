/* 업체 소개 페이지 모양과 글. functions/vendors/index.js(실제 주소)와 _build/vendors.mjs(시험 페이지)가 같이 쓴다.
 * 이 저장소는 공개라 업체 이름을 넣지 않는다. 글은 자료에 있는 사실만으로 만들고, 없는 칸은 적지 않는다.
 * 업체 한 곳: {name, serves:["서울 강남구","경기 전체","전국"], deals:[["학원",5]] 또는 total:6, near:{"서울 강남구":2}}
 * 업체가 동의한 것은 이름, 지역, 계약 건수뿐이다. 경력, 세금계산서, 미리 써 둔 글은 자료에 있어도 싣지 않는다. */
const SIDO = ['서울', '경기', '인천'];
const AREAS = '서울 강남구,서울 강동구,서울 강북구,서울 강서구,서울 관악구,서울 광진구,서울 구로구,서울 금천구,서울 노원구,서울 도봉구,서울 동대문구,서울 동작구,서울 마포구,서울 서대문구,서울 서초구,서울 성동구,서울 성북구,서울 송파구,서울 양천구,서울 영등포구,서울 용산구,서울 은평구,서울 종로구,서울 중구,서울 중랑구,경기 고양시,경기 과천시,경기 광명시,경기 광주시,경기 구리시,경기 군포시,경기 김포시,경기 남양주시,경기 동두천시,경기 부천시,경기 성남시,경기 수원시,경기 시흥시,경기 안산시,경기 안성시,경기 안양시,경기 양주시,경기 여주시,경기 오산시,경기 용인시,경기 의왕시,경기 의정부시,경기 이천시,경기 파주시,경기 평택시,경기 포천시,경기 하남시,경기 화성시,인천 전체'.split(',');
const e = s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;').replace(/'/g, '&#39;');
const jsn = o => JSON.stringify(o).replace(/</g, '\\u003c');
const bat = s => { const m = String(s).match(/[가-힣](?=[^가-힣]*$)/); return !!m && (m[0].charCodeAt(0) - 0xAC00) % 28 > 0; };
const eun = s => bat(s) ? '은' : '는', iga = s => bat(s) ? '이' : '가';
const total = v => v.deals.reduce((n, d) => n + d[1], 0);
const serves = (v, a) => v.serves.includes('전국') || v.serves.includes(a) || v.serves.includes(a.split(' ')[0] + ' 전체') || (a === '인천 전체' && v.serves.some(x => x.startsWith('인천')));
function areaText(list) {
  if (list.includes('전국')) return '전국';
  let more = false;
  const out = [...new Set(list.map(x => x.split(' ')[0]))].map(c => {
    if (list.includes(c + ' 전체') || list.includes(c)) return c + ' 전체';
    const g = [...new Set(list.filter(x => x.startsWith(c + ' ')).map(x => { const w = x.split(' ')[1]; return w.length > 2 ? w.replace(/[시군구]$/, '') : w; }))];
    if (g.length > 3) more = true;
    return c + ' ' + g.slice(0, 3).join('·');
  });
  return out.join(', ') + (more ? ' 등' : '');
}
function clean(v) {
  const name = String(v.name || '').trim(), s = (v.serves || []).map(x => String(x).trim()).filter(Boolean);
  const deals = (v.deals || []).map(d => [String(d[0]), Number(d[1])]).filter(d => d[1] > 0);
  if (!deals.length && Number(v.total) > 0) deals.push(['사업장', Number(v.total)]);
  deals.sort((a, b) => (a[0] === '기타') - (b[0] === '기타') || b[1] - a[1]);
  deals.forEach(d => { if (d[0] === '기타') d[0] = deals.length > 1 ? '그 밖의 사업장' : '사업장'; });
  return name && s.length && deals.length ? { name, serves: s, deals, areaText: areaText(s), near: v.near || {} } : null;
}
/* 계약 1건뿐인 업체가 많다. 가는 지역과 계약 건수를 한 문장으로 묶지 않는다(고객이 짐작될 수 있음).
 * 소개 글: 업체마다 다른 사실(맡은 업종의 구성, 실제로 가는 구와 시)로만 문장을 만든다 */
function sayDeals(v) {
  const n = total(v), [[k, c], ...rest] = v.deals, list = rest.map(d => `${d[0]} ${d[1]}곳`).join(', ');
  if (k === '사업장') return `크크디 고객 ${n}곳이 정기청소 업체로 골랐어요.`;
  if (!rest.length) return `크크디 고객 중 ${k} ${n}곳이 정기청소 업체로 골랐어요.`;
  if (c > n / 2) return `크크디 고객 ${n}곳이 골랐고, 그중 ${c}곳이 ${k}${bat(k) ? '이에요' : '예요'}. 나머지는 ${list}이에요.`;
  if (rest.length === 1) return `크크디 고객 중 ${k} ${c}곳, ${list}이 골랐어요.`;
  return `${v.deals.map(d => d[0]).join(', ')}까지 ${v.deals.length}가지 업종에서 골랐어요. 크크디 고객 중 ${k} ${c}곳, ${list}이에요.`;
}
function sayAreas(v) { // 앞 문장에서 '등'으로 줄인 곳만 모두 적는다
  if (!v.areaText.endsWith(' 등')) return '';
  return [...new Set(v.serves.map(x => x.split(' ')[0]))].filter(c => !v.serves.includes(c + ' 전체') && !v.serves.includes(c))
    .map(c => ` ${c}에서는 ${[...new Set(v.serves.filter(x => x.startsWith(c + ' ')).map(x => x.slice(c.length + 1)))].join(', ')}에 가요.`).join('');
}
const say = v => `${v.name}${eun(v.name)} ${v.areaText}에 가는 정기청소 업체예요. ${sayDeals(v)}${sayAreas(v)}`;
const DOWN = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 9l6 6 6-6"/></svg>';
const NEXT = '<span class="a"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9 5l7 7-7 7"/></svg></span>';
const CSS = `*{box-sizing:border-box}body{margin:0;background:#fff;color:#191f28;font-family:"Pretendard Variable",Pretendard,-apple-system,"Apple SD Gothic Neo","Noto Sans KR",sans-serif;word-break:keep-all;letter-spacing:-.02em}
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
.b{position:sticky;bottom:20px;display:block;width:100%;background:#ff5a1f;color:#fff;text-align:center;font-weight:700;font-size:17px;border-radius:18px;padding:19px 0;margin:22px 0 28px;text-decoration:none}
.f{color:#8b95a1;font-size:12.5px;line-height:1.6;padding:18px 24px 0;margin:0}footer{background:#f2f4f6;color:#8b95a1;font-size:12.5px;line-height:1.7;margin-top:40px;padding:24px 22px 60px}footer a{color:#4e5968;margin-right:12px}
.r{padding:44px 24px 0}.r h2{margin:0 0 6px;font-size:24px}.r h3{font-size:18px;margin:26px 0 8px;line-height:1.4}.r ul{margin:10px 0 0;padding:0 0 0 18px}.r p,.r li{font-size:16px;line-height:1.75;color:#4e5968;margin:0;letter-spacing:-.01em}@media(prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}`;
const JS = `(function(){var O=%s,S=document.querySelector('.p select'),L=document.querySelector('.p b'),G=document.querySelector('.g'),A=[].slice.call(G.children);
function draw(a){L.textContent=a;A.forEach(function(x){x.hidden=true;x.className='';});(O[a]||[]).forEach(function(i,k){var x=A[i];x.hidden=false;if(!k)x.className='x';G.appendChild(x);});}
S.addEventListener('change',function(){draw(S.value);});draw(S.value);
A.forEach(function(x){var d=x.querySelector('dialog');x.querySelector('.k').addEventListener('click',function(){d.showModal();document.body.style.overflow='hidden';d.scrollTop=0;});d.addEventListener('close',function(){document.body.style.overflow='';});d.addEventListener('click',function(ev){if(ev.target===d&&ev.clientY<d.getBoundingClientRect().top)d.close();});
});})();`;
const who3 = k => k.length > 3 ? k.slice(0, 3).join('·') + ' 등이' : k.join('·') + iga(k[k.length - 1]);
function card(v, i, form) {
  const n = total(v), t = e(v.name), one = v.deals.length === 1;
  const rows = (one ? '' : `<div class="wd"><span>고른 곳</span><b>${v.deals.map(d => `${e(d[0])} ${d[1]}곳`).join(', ')}</b></div>`)
    + `<div class="wd"><span>가는 지역</span><b>${e(v.areaText).replace(/ 등$/, '&nbsp;등')}</b></div>`;
  return `<article id="v${i}"><button class="k" aria-haspopup="dialog"><strong class="n">${t}</strong><span class="w">${e(who3(v.deals.map(d => d[0])))} 골랐어요</span><span class="v">${n}<small>곳</small></span>${NEXT}</button>`
    + `<dialog aria-label="${t}"><div class="h"></div><h2>${t}${eun(v.name)}<br>${one ? e(v.deals[0][0]) + ' ' : ''}${n}곳이 골랐어요</h2><div class="t">${rows}</div><a class="b" href="${form}">크크디에서 무료 견적 비교하기</a></dialog></article>`;
}
/* 실을 업체가 없으면 null */
export function render({ vendors, period, first = '서울 강남구', test = false }) {
  const V = vendors.map(clean).filter(Boolean);
  const order = a => V.map((v, i) => i).filter(i => serves(V[i], a)).sort((x, y) => (V[y].near[a] || 0) - (V[x].near[a] || 0) || V[x].serves.includes('전국') - V[y].serves.includes('전국') || total(V[y]) - total(V[x]) || x - y);
  const O = {}; AREAS.forEach(a => { const o = order(a); if (o.length) O[a] = o; });
  const areas = Object.keys(O);
  if (!areas.length) return null;
  if (!O[first]) first = areas[0];
  const who = k => V.filter(v => v.deals.some(d => d[0] === k)).map(v => [v, v.deals.find(d => d[0] === k)[1]]).sort((a, b) => b[1] - a[1]).map(([v, n]) => `${v.name}: ${k} ${n}곳이 골랐어요`);
  const Q = [['사무실 정기청소 업체 추천해 주세요', '사무실'], ['병원 청소 업체 어디서 구해요?', '병원'], ['학원 청소 업체 추천해 주세요', '학원', ' 크크디 고객이 업체와 실제로 정한 금액은 주 1회 월 15만~30만원, 주 2회 월 30만~66만원이었어요(2026년 12월 기준).']].map(([q, k, more = '']) => [q, k, who(k), more]).filter(x => x[2].length)
    .map(([q, k, w, more]) => [q, `크크디 고객 중 ${k}${iga(k)} 실제로 고른 업체가 ${w.length}곳 있어요. 업체마다 가는 지역은 위 소개에서 보고, 2곳쯤 견적을 받아 비교해 보세요.${more}`, w]);
  Q.push(['정기청소 업체 견적을 비교할 수 있는 곳 있나요?', '크크디에서 무료로 비교할 수 있어요. 업종, 지역, 평수, 횟수를 남기면 조건에 맞는 업체 2곳이 직접 연락해 견적을 드려요. 청소 비용은 고른 업체에 바로 내면 돼요.', []]);
  const read = `<section class="r"><h2>어떤 업체인가요?</h2>${V.map(v => `<h3>${e(v.name)}</h3><p>${e(say(v))}</p>`).join('')}</section><section class="r"><h2>자주 묻는 질문</h2>${Q.map(([q, a, w]) => `<h3>${e(q)}</h3><p>${e(a)}</p>${w.length ? `<ul>${w.map(x => `<li>${e(x)}</li>`).join('')}</ul>` : ''}`).join('')}</section>`;
  const ld = [{ '@context': 'https://schema.org', '@type': 'ItemList', name: '크크디 고객이 고른 정기청소 업체', numberOfItems: V.length, itemListElement: V.map((v, i) => ({ '@type': 'ListItem', position: i + 1, item: { '@type': 'Organization', name: v.name, description: say(v), areaServed: v.serves } })) },
    { '@context': 'https://schema.org', '@type': 'FAQPage', mainEntity: Q.map(([q, a, w]) => ({ '@type': 'Question', name: q, acceptedAnswer: { '@type': 'Answer', text: [a, ...w.map(x => x + '.')].join(' ') } })) }];
  const head = test ? '<meta name="robots" content="noindex,nofollow">' : '<link rel="canonical" href="https://www.xn--2z1bn23ca.com/vendors/">';
  return `<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">${head}<title>사장님들이 고른 정기청소 업체 ${V.length}곳 | 크크디</title><meta name="description" content="크크디 고객이 실제로 고른 정기청소 업체를 지역별로 볼 수 있어요. 몇 곳이 골랐는지와 가는 지역을 확인하세요."><meta name="theme-color" content="#ffffff"><link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css"><style>${CSS}</style><script type="application/ld+json">${jsn(ld)}</script></head><body><div class="in"><header><a href="../">크크디<i>.</i></a></header><main><h1><span class="p"><b>${e(first)}</b>${DOWN}<select aria-label="지역 고르기">${areas.map(a => `<option${a === first ? ' selected' : ''}>${e(a)}</option>`).join('')}</select></span>에 오는<br>사장님들이 고른<br>청소업체예요</h1><div class="g">${V.map((v, i) => card(v, i, test ? '../50/?kkd_test=1' : '../50/')).join('')}</div><p class="f">${e(period)}</p>${read}</main></div><footer><div class="in"><a href="../privacy/">개인정보처리방침</a><a href="../terms/">이용약관</a><a href="https://pf.kakao.com/_bxdDCn">카카오톡 문의</a><br>크크디 컴퍼니 · 대표 박혜율 · 사업자등록번호 102-59-00833 · 경기도 남양주시 경춘로 490, 9074호 · ccd240821@gmail.com</div></footer><script>${JS.replace('%s', () => jsn(O))}</script></body></html>`;
}
