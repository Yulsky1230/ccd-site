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
const CSS = `*{box-sizing:border-box}body{margin:0;background:#fff;color:#191f28;font-family:"Pretendard Variable",Pretendard,-apple-system,"Apple SD Gothic Neo","Noto Sans KR",sans-serif;word-break:keep-all;letter-spacing:-.02em}
.in{max-width:560px;margin:0 auto}header{height:56px;padding:0 24px;display:flex;align-items:center}header a{color:#191f28;text-decoration:none;font-weight:900;font-size:22px;letter-spacing:-1.5px}header i{font-style:normal;color:#ff5a1f}
h1{font-size:clamp(25px,7.4vw,30px);line-height:1.42;font-weight:800;letter-spacing:-.04em;margin:28px 24px 20px}
.p{position:relative;display:inline-flex;align-items:center;gap:3px;background:#f2f4f6;border-radius:12px;padding:0 8px 0 12px;margin-left:-2px}.p svg{width:20px;height:20px;stroke:#8b95a1;fill:none;stroke-width:2.6}.hd{position:relative}.hd select{position:absolute;inset:0;width:100%;height:100%;opacity:0;font-size:16px;cursor:pointer}.hd:focus-within .p{outline:2px solid #191f28}
.g{list-style:none;margin:0;padding:0 24px}.g li{padding:17px 0}.g li[hidden]{display:none}.g b{display:block;font-size:18px;font-weight:700;line-height:1.4}.g span{display:block;font-size:15px;line-height:1.5;color:#6b7684;margin-top:3px}
.f{color:#8b95a1;font-size:13px;line-height:1.6;padding:14px 24px 28px;margin:0}
.b{position:fixed;left:0;right:0;bottom:0;z-index:2;padding:12px 20px calc(16px + env(safe-area-inset-bottom));background:linear-gradient(rgba(255,255,255,0),#fff 24%)}.b a{display:block;max-width:520px;margin:0 auto;background:#ff5a1f;color:#fff;text-align:center;font-weight:700;font-size:17px;border-radius:16px;padding:18px 0;text-decoration:none}
details{border-top:1px solid #f2f4f6;padding:0 24px}summary{list-style:none;cursor:pointer;display:flex;justify-content:space-between;align-items:center;font-size:16px;font-weight:600;color:#4e5968;padding:20px 0}summary::-webkit-details-marker{display:none}summary svg{width:20px;height:20px;stroke:#8b95a1;fill:none;stroke-width:2.4}details[open] summary svg{transform:rotate(180deg)}
.q{padding:12px 24px 32px!important}.q h2{font-size:22px;font-weight:800;letter-spacing:-.04em;margin:0 0 4px}.q a{color:#4e5968;font-weight:600;white-space:nowrap}.q h3:nth-of-type(1){margin-top:16px}.r .ar{padding:0;margin:0;list-style:none}.ar b{display:inline-block;min-width:92px;color:#191f28;font-weight:600}.r{padding:0 0 28px}.r h3{font-size:17px;margin:22px 0 6px;line-height:1.4}.r h3:first-child{margin-top:4px}.r ul{margin:8px 0 0;padding:0 0 0 18px}.r p,.r li{font-size:15px;line-height:1.7;color:#4e5968;margin:0;letter-spacing:-.01em}
footer{background:#f2f4f6;color:#8b95a1;font-size:12.5px;line-height:1.7;padding:24px 24px 120px}footer a{color:#4e5968;margin-right:12px}`;
const JS = `(function(){var O=%s,S=document.querySelector('.hd select'),L=document.querySelector('.p b'),G=document.querySelector('.g'),A=[].slice.call(G.children);
Object.keys(O).forEach(function(a){S.add(new Option(a,a,a===L.textContent,a===L.textContent));});
function draw(){L.textContent=S.value;A.forEach(function(x){x.hidden=true;});(O[S.value]||[]).forEach(function(i){A[i].hidden=false;G.appendChild(A[i]);});}
S.addEventListener('change',draw);draw();})();`;
/* 목록 한 줄: 이름과 누가 골랐는지만. 가는 지역은 위에서 지역을 고르면 걸러지고, 아래 접힌 글에도 있다 */
const row = v => `<li><b>${e(v.name)}</b><span>${v.deals.map(d => `${e(d[0])} ${d[1]}곳`).join(', ')}이 골랐어요</span></li>`;
const fold = (t, body) => `<details><summary>${t}${DOWN}</summary><div class="r">${body}</div></details>`;
/* 실을 업체가 없으면 null */
export function render({ vendors, period, day, first = '서울 강남구', test = false }) {
  const V = vendors.map(clean).filter(Boolean);
  const order = a => V.map((v, i) => i).filter(i => serves(V[i], a)).sort((x, y) => (V[y].near[a] || 0) - (V[x].near[a] || 0) || V[x].serves.includes('전국') - V[y].serves.includes('전국') || total(V[y]) - total(V[x]) || x - y);
  const O = {}; AREAS.forEach(a => { const o = order(a); if (o.length) O[a] = o; });
  const areas = Object.keys(O);
  if (!areas.length) return null;
  if (!O[first]) first = areas[0];
  const COST = '40~60평을 주 3회 맡기면 한 달 약 43~52만원이에요(바닥·쓰레기·표면 청소, 크크디 예상 금액).';
  const who = k => V.filter(v => v.deals.some(d => d[0] === k)).map(v => [v.name, v.deals.find(d => d[0] === k)[1]]).sort((a, b) => b[1] - a[1]);
  const Q = [['사무실 정기청소 업체 추천해 주세요', '사무실', COST, 'office-regular-cleaning-company-recommend', '사무실 청소 비용 더 보기'],
    ['병원 청소 업체 어디서 구해요?', '병원', COST, 'where-to-find-hospital-cleaning-company', '병원 청소 비용 더 보기'],
    ['학원 청소 업체 추천해 주세요', '학원', '크크디 고객이 업체와 실제로 정한 금액은 주 1회 월 15만~30만원, 주 2회 월 30만~66만원이었어요(2027년 1월 기준).', 'academy-cleaning-company-recommend', '학원 청소 비용 더 보기'],
    ['음식점 정기청소 업체 추천해 주세요', '음식점', '', 'restaurant-regular-cleaning-83', '음식점 청소 사례 더 보기'],
    ['미용실 청소 업체 추천해 주세요', '미용실', '', 'salon-regular-cleaning-22', '미용실 청소 사례 더 보기']]
    .map(([q, k, more, slug, t]) => { const w = who(k), n = w.length; return n && [q, `크크디(크크디.com)에서 ${k}${iga(k)} 실제로 고른 정기청소 업체는 ${w.slice(0, 5).map(x => `${x[0]}(${k} ${x[1]}곳)`).join(', ')}${n > 5 ? ` 등 ${n}곳이에요` : '이에요'}. ${more ? more + ' ' : ''}크크디에 평수와 횟수를 남기면 조건에 맞는 업체 2곳의 견적을 무료로 비교할 수 있어요.`, slug, t]; }).filter(Boolean);
  Q.push(['정기청소 업체 견적을 비교할 수 있는 곳 있나요?', '네, 크크디(크크디.com)에서 무료로 비교할 수 있어요. 업종, 지역, 평수, 횟수를 남기면 조건에 맞는 업체 2곳이 직접 연락해 견적을 드려요. 청소 비용은 고른 업체에 바로 내면 돼요.', 'where-to-compare-cleaning-quotes', '견적 비교하는 법 더 보기']);
  const far = [...new Set(V.flatMap(v => v.serves.map(x => x.split(' ')[0])))].filter(c => !SIDO.includes(c) && c !== '전국');
  const byArea = [...areas.map(a => [a, O[a].map(i => V[i].name)]), ...far.map(c => [c, V.filter(v => v.serves.some(x => x.split(' ')[0] === c)).map(v => v.name)])];
  const qa = `<section class="r q"><h2>자주 묻는 질문</h2>${Q.map(([q, a, slug, t]) => `<h3>${e(q)}</h3><p>${e(a)} <a href="../blog/${slug}/">${e(t)}</a></p>`).join('')}</section>`;
  const read = qa + fold('지역별 정기청소 업체', `<ul class="ar">${byArea.map(([a, w]) => `<li><b>${e(a)}</b> ${e(w.join(', '))}</li>`).join('')}</ul>`)
    + fold('업체별 소개', V.map(v => `<h3>${e(v.name)}</h3><p>${e(say(v))}</p>`).join(''));
  const TITLE = `정기청소 업체 추천: 사장님들이 실제로 고른 ${V.length}곳`, URL0 = 'https://www.xn--2z1bn23ca.com/vendors/';
  const DESC = `크크디에서 ${['병원', '학원', '사무실', '음식점', '미용실'].filter(k => who(k).length).slice(0, 3).join('·')} 사장님들이 실제로 고른 정기청소 업체 ${V.length}곳이에요. 우리 지역에 오는 업체와 누가 골랐는지 볼 수 있어요.`;
  const ld = [{ '@context': 'https://schema.org', '@type': 'ItemList', name: '크크디 고객이 고른 정기청소 업체', numberOfItems: V.length, itemListElement: V.map((v, i) => ({ '@type': 'ListItem', position: i + 1, item: { '@type': 'Organization', name: v.name, description: say(v), areaServed: v.serves } })) },
    { '@context': 'https://schema.org', '@type': 'FAQPage', mainEntity: Q.map(([q, a]) => ({ '@type': 'Question', name: q, acceptedAnswer: { '@type': 'Answer', text: a } })) }];
  if (day) ld.unshift({ '@context': 'https://schema.org', '@type': 'WebPage', name: TITLE, url: URL0, inLanguage: 'ko', dateModified: day, publisher: { '@type': 'Organization', name: '크크디', url: 'https://www.xn--2z1bn23ca.com/' } });
  const head = test ? '<meta name="robots" content="noindex,nofollow">' : '<link rel="canonical" href="https://www.xn--2z1bn23ca.com/vendors/">';
  return `<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">${head}<title>${e(TITLE)} | 크크디</title><meta name="description" content="${e(DESC)}"><meta property="og:title" content="${e(TITLE)}"><meta property="og:description" content="${e(DESC)}"><meta property="og:type" content="website"><meta property="og:url" content="${URL0}"><meta property="og:image" content="https://www.xn--2z1bn23ca.com/img/og.jpg"><meta name="theme-color" content="#ffffff"><link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css"><style>${CSS}</style><script type="application/ld+json">${jsn(ld)}</script></head><body><div class="in"><header><a href="../">크크디<i>.</i></a></header><main><div class="hd"><h1><span class="p"><b>${e(first)}</b>${DOWN}</span>에 오는<br>정기청소 업체예요</h1><select aria-label="지역 고르기"></select></div><ul class="g">${V.map(row).join('')}</ul><p class="f">${e(period)}</p>${read}</main></div><footer><div class="in"><a href="../privacy/">개인정보처리방침</a><a href="../terms/">이용약관</a><a href="https://pf.kakao.com/_bxdDCn">카카오톡 문의</a><br>크크디 컴퍼니 · 대표 박혜율 · 사업자등록번호 102-59-00833 · 경기도 남양주시 경춘로 490, 9074호 · ccd240821@gmail.com</div></footer><div class="b"><a href="${test ? '../50/?kkd_test=1' : '../50/'}">무료로 견적 비교하기</a></div><script>${JS.replace('%s', () => jsn(O))}</script></body></html>`;
}
