/* 업체 소개 페이지(/vendors/) — 바른오더에서 동의한 업체 목록을 받아 그때그때 만든다. 동의가 들어오면 사람 손 없이 소개 글이 실린다.
 * 이름은 저장소에 남지 않고, 업체가 동의를 거두면 목록에서 빠져 5분 안에 소개 글도 내려간다(목록을 못 읽는 동안은 최대 하루).
 * 환경 변수(Secret): VENDOR_FEED_KEY 하나. 없으면 꺼진 상태(404). 아래 주소와 공개용 publishable 키는 문의폼(50/index.html)이 쓰는 것과 같다.
 * 받는 것: 바른오더 kkd_biz_intro_feed_v1(p_key) → {ok:true, vendors:[{name, serves:["서울 강남구"], deals:[["학원",5]], total, agreed_at}]}
 * 목록을 못 읽으면(오류, 열쇠 틀림) 하루 안에 만든 마지막 페이지를 보여 준다. 정상 응답인데 비었으면 바로 내린다.
 */
import { render } from '../../_build/vendors-page.mjs';
const FEED = 'https://ermhotfporehahfbuptt.supabase.co/rest/v1/rpc/kkd_biz_intro_feed_v1', PUB = 'sb_publishable_MKasfsG9VVK-9TsBhDhMOw_sviELJHT';
const KEEP_SEC = 300, LAST_SEC = 86400;
const day = t => { const d = new Date(t + 9 * 36e5); return `${d.getUTCFullYear()}년 ${d.getUTCMonth() + 1}월 ${d.getUTCDate()}일`; };

async function feed(env) {
  const h = { 'Content-Type': 'application/json', apikey: PUB };
  const r = await fetch(FEED, { method: 'POST', headers: h, body: JSON.stringify({ p_key: env.VENDOR_FEED_KEY }), signal: AbortSignal.timeout(8000) });
  const j = r.ok ? await r.json() : null;
  if (!j || j.ok !== true || !Array.isArray(j.vendors)) throw new Error('feed ' + r.status);
  return j.vendors.filter(v => v && v.agreed_at); // 동의한 때가 없으면 싣지 않는다
}

// 이 사이트는 없는 주소에 홈 화면을 200으로 주기 때문에, 실을 업체가 없을 때는 여기서 직접 404를 준다
const gone = () => new Response('아직 준비 중인 페이지예요.', { status: 404, headers: { 'Content-Type': 'text/plain;charset=utf-8', 'Cache-Control': 'no-store' } });

export const onRequestHead = ctx => onRequestGet(ctx);
export async function onRequestGet(ctx) {
  const env = ctx.env;
  if (!env.VENDOR_FEED_KEY) return gone();
  const cache = globalThis.caches && caches.default, key = new Request(new URL('/vendors/', ctx.request.url)), last = new Request(new URL('/vendors/?last=1', ctx.request.url));
  const hit = cache && await cache.match(key);
  if (hit) return hit;
  let list;
  try { list = await feed(env); } catch (err) {
    console.warn('vendors ' + err.message);
    const old = cache && await cache.match(last);
    if (old) return new Response(old.body, { headers: { 'Content-Type': 'text/html;charset=utf-8', 'Cache-Control': 'no-store' } });
    return new Response('잠시 뒤 다시 열어 주세요.', { status: 503, headers: { 'Content-Type': 'text/plain;charset=utf-8', 'Retry-After': '300', 'Cache-Control': 'no-store' } });
  }
  const html = render({ vendors: list, day: new Date(Date.now() + 9 * 36e5).toISOString().slice(0, 10), period: `크크디 고객이 실제로 계약한 곳만 셌어요. ${day(Date.now())} 기준` });
  if (!html) { if (cache) await cache.delete(last); return gone(); }
  const res = new Response(html, { headers: { 'Content-Type': 'text/html;charset=utf-8', 'Cache-Control': `public, max-age=0, s-maxage=${KEEP_SEC}` } });
  if (cache) ctx.waitUntil(Promise.all([cache.put(key, res.clone()), cache.put(last, new Response(html, { headers: { 'Content-Type': 'text/html;charset=utf-8', 'Cache-Control': `public, s-maxage=${LAST_SEC}` } }))]));
  return res;
}
