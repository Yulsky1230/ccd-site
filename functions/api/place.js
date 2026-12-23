/* 가게 주소 확인 (12/23 SKY): 정부 상가정보에서 찾은 주소가 카카오 지도에도 같은 곳으로 나오는지 그때그때 물어봐요.
 * 상가정보는 석 달쯤 늦어서 이사한 가게가 섞여 있어요(92곳 중 5곳). 둘이 같을 때만 업체에 넘겨요.
 * 카카오 검색 결과는 저장하거나 돌려주지 않고 같다/다르다만 답해요(카카오 운영 정책: 결과 저장 금지).
 * 환경 변수(Secret): KAKAO_REST_KEY — 없으면 늘 same:false
 * 요청: POST { name, addr } → { ok, same }   addr 예) '경기 성남시 분당구 돌마로 364'
 */
var SIDO = { 서울특별시: '서울', 서울시: '서울', 인천광역시: '인천', 인천시: '인천', 경기도: '경기' };
export function nm(s) { return String(s || '').replace(/주식회사|유한회사|\(주\)|\(유\)|㈜|^주\)/g, '').replace(/[^0-9a-zA-Z가-힣]/g, '').toLowerCase(); }
export function adKey(s) { return String(s || '').trim().replace(/^\S+/, function (x) { return SIDO[x] || x; }).replace(/\s+/g, ''); }
export function area(addr) { var t = String(addr || '').trim().split(/\s+/), out = [SIDO[t[0]] || t[0]]; for (var i = 1; i < t.length && /^[가-힣]+(시|군|구)$/.test(t[i]); i++) out.push(t[i]); return out; }
// 같은 시·구 안에서 이름이 맞는 곳이 모두 그 주소일 때만 true. 지도에 없거나 다른 주소가 하나라도 있으면 false
export function same(name, addr, docs) {
  var q = nm(name), a = area(addr), want = adKey(addr), n = 0, other = 0; if (q.length < 3 || a.length < 2) return false;
  docs.forEach(function (d) {
    var p = nm(d.place_name), t = String(d.address_name || '').split(/\s+/); t[0] = SIDO[t[0]] || t[0];
    if (p.length < 3 || (p.indexOf(q) < 0 && q.indexOf(p) < 0) || /주차장|ATM|충전소|화장실|정류장/.test(d.place_name)) return;
    if (a.some(function (x, i) { return i ? t.indexOf(x) < 0 : t[0] !== x; })) return;
    if (adKey(d.road_address_name) === want || adKey(d.address_name) === want) n++; else other++;
  });
  return n > 0 && !other;
}
function json(o) { return new Response(JSON.stringify(o), { headers: { 'Content-Type': 'application/json;charset=utf-8', 'Cache-Control': 'no-store' } }); }
export async function onRequestPost(ctx) {
  try {
    var b = JSON.parse((await ctx.request.text()).slice(0, 1000) || '{}'), name = String(b.name || '').trim().slice(0, 60), addr = String(b.addr || '').trim().slice(0, 120);
    if (!name || !addr) return json({ ok: true, same: false });
    if (!ctx.env.KAKAO_REST_KEY) return json({ ok: false, same: false, why: 'no_key' });
    var sig = AbortSignal.timeout(3000);   // 느리면 포기: 오더 등록을 늦추지 않아요
    var L = await Promise.all([area(addr).join(' ') + ' ' + name, name].map(async function (q) {
      var r = await fetch('https://dapi.kakao.com/v2/local/search/keyword.json?size=15&query=' + encodeURIComponent(q), { headers: { Authorization: 'KakaoAK ' + ctx.env.KAKAO_REST_KEY }, signal: sig });
      if (!r.ok) throw new Error('kakao ' + r.status);
      return (await r.json()).documents || [];
    }));
    return json({ ok: true, same: same(name, addr, L[0].concat(L[1])) });
  } catch (e) { console.warn('place ' + e.message); return json({ ok: false, same: false, why: 'error' }); }
}
