/* 업체 소개 페이지(/vendors/) — 바른오더에서 동의한 업체 목록을 받아 그때그때 만든다. 동의가 들어오면 사람 손 없이 소개 글이 실린다.
 * 이름은 저장소에 남지 않고, 업체가 동의를 거두면 목록에서 빠져 5분 안에 소개 글도 내려간다.
 * 환경 변수(Secret): VENDOR_FEED_URL, VENDOR_FEED_KEY, 선택 VENDOR_FEED_APIKEY. 없으면 꺼진 상태(없는 페이지와 같음).
 * 받는 모양(바른오더와 맞춘 뒤 고칠 것): {ok:true, vendors:[{name, serves, deals 또는 total, agreed_at}]}
 */
import { render } from '../../_build/vendors-page.mjs';
const KEEP_SEC = 300;
const day = t => { const d = new Date(t + 9 * 36e5); return `${d.getUTCFullYear()}년 ${d.getUTCMonth() + 1}월 ${d.getUTCDate()}일`; };

async function feed(env) {
  const h = { 'Content-Type': 'application/json' };
  if (env.VENDOR_FEED_APIKEY) h.apikey = env.VENDOR_FEED_APIKEY;
  const r = await fetch(env.VENDOR_FEED_URL, { method: 'POST', headers: h, body: JSON.stringify({ p_key: env.VENDOR_FEED_KEY }), signal: AbortSignal.timeout(8000) });
  const j = r.ok ? await r.json() : null;
  if (!j || j.ok !== true || !Array.isArray(j.vendors)) throw new Error('feed ' + r.status);
  return j.vendors.filter(v => v && v.agreed_at); // 동의한 때가 없으면 싣지 않는다
}

export async function onRequestGet(ctx) {
  const env = ctx.env;
  if (!env.VENDOR_FEED_URL || !env.VENDOR_FEED_KEY) return ctx.next();
  const cache = globalThis.caches && caches.default, key = new Request(new URL('/vendors/', ctx.request.url));
  const hit = cache && await cache.match(key);
  if (hit) return hit;
  let list;
  try { list = await feed(env); } catch (err) {
    // 동의를 거둔 업체가 남지 않도록 옛 페이지를 대신 보여 주지 않는다
    console.warn('vendors ' + err.message);
    return new Response('잠시 뒤 다시 열어 주세요.', { status: 503, headers: { 'Content-Type': 'text/plain;charset=utf-8', 'Retry-After': '300', 'Cache-Control': 'no-store' } });
  }
  const html = render({ vendors: list, period: `${day(Date.now())}까지 업체가 크크디 고객과 계약했다고 알려 준 정기청소 기준이에요.` });
  if (!html) return ctx.next();
  const res = new Response(html, { headers: { 'Content-Type': 'text/html;charset=utf-8', 'Cache-Control': `public, max-age=0, s-maxage=${KEEP_SEC}` } });
  if (cache) ctx.waitUntil(cache.put(key, res.clone()));
  return res;
}
