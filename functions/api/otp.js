/* 크크디 문의폼 인증번호 — Cloudflare Pages Function (구글 Apps Script 호출 한도 우회용)
 * 기존 Apps Script 인증번호 서버와 같은 규칙·같은 토큰 형식(접수 서버가 OTP_SECRET으로 그대로 확인).
 * 환경 변수(Secret): SOLAPI_API_KEY, SOLAPI_API_SECRET, SOLAPI_SENDER, OTP_SECRET
 * 선택 바인딩: OTP_KV (KV) — 있으면 재발송 간격·하루 횟수·입력 시도를 전 세계 공통으로 셈
 */
var OTP_SLOT_MS = 180000, RESEND_GAP_SEC = 30, DAILY_LIMIT = 10, MAX_TRIES = 5, TOKEN_TTL_SEC = 1800;
var TEST_PHONES = ['01091921863', '01026813292', '01024841863'];
var enc = new TextEncoder();

function json(o, status) {
  return new Response(JSON.stringify(o), { status: status || 200, headers: { 'Content-Type': 'application/json;charset=utf-8', 'Cache-Control': 'no-store' } });
}
async function hmacRaw(secret, data) {
  var k = await crypto.subtle.importKey('raw', enc.encode(secret), { name: 'HMAC', hash: 'SHA-256' }, false, ['sign']);
  return new Uint8Array(await crypto.subtle.sign('HMAC', k, enc.encode(data)));
}
function hex(u8) { return Array.prototype.map.call(u8, function (b) { return ('0' + b.toString(16)).slice(-2); }).join(''); }
function b64url(u8) { var s = ''; for (var i = 0; i < u8.length; i++) s += String.fromCharCode(u8[i]); return btoa(s).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, ''); }
async function codeFor(secret, phone, slot) {
  var h = await hmacRaw(secret, 'otp:' + phone + ':' + slot);
  var n = ((h[0] << 24) | (h[1] << 16) | (h[2] << 8) | h[3]) >>> 0;
  return String(100000 + (n % 900000));
}
async function makeToken(secret, phone) {
  var exp = Math.floor(Date.now() / 1000) + TOKEN_TTL_SEC;
  return exp + '.' + b64url(await hmacRaw(secret, phone + '.' + exp));
}
async function solapiSend(env, to, text) {
  var date = new Date().toISOString();
  var salt = hex(crypto.getRandomValues(new Uint8Array(16)));
  var sig = hex(await hmacRaw(env.SOLAPI_API_SECRET, date + salt));
  var r = await fetch('https://api.solapi.com/messages/v4/send', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', Authorization: 'HMAC-SHA256 apiKey=' + env.SOLAPI_API_KEY + ', date=' + date + ', salt=' + salt + ', signature=' + sig },
    body: JSON.stringify({ message: { to: to, from: env.SOLAPI_SENDER, text: text } })
  });
  if (!r.ok) console.warn('solapi ' + r.status);
  return r.ok;
}
function kstDay() { return new Date(Date.now() + 9 * 3600 * 1000).toISOString().slice(0, 10).replace(/-/g, ''); }

export async function onRequestPost(ctx) {
  try { return await handle(ctx); } catch (e) { console.warn('otp error ' + e); return json({ ok: false, message: '잠시 후 다시 시도해 주세요' }); }
}
async function handle(ctx) {
  var env = ctx.env, req = ctx.request, body;
  if (!env.OTP_SECRET || !env.SOLAPI_API_KEY || !env.SOLAPI_API_SECRET || !env.SOLAPI_SENDER) return json({ ok: false, message: '인증 서버 준비 중이에요' });
  var origin = req.headers.get('Origin') || '';
  if (origin && !/^https:\/\/(www\.)?(xn--2z1bn23ca\.com|ccd-site\.pages\.dev|[a-z0-9-]+\.ccd-site\.pages\.dev)$/.test(origin)) return json({ ok: false, message: '잘못된 요청이에요' }, 403);
  try { body = JSON.parse(await req.text() || '{}'); } catch (e) { return json({ ok: false, message: '잘못된 요청이에요' }); }
  var phone = String(body.phone || '').replace(/\D/g, '');
  if (!/^01[016789]\d{7,8}$/.test(phone)) return json({ ok: false, message: '휴대폰 번호를 확인해 주세요' });
  var kv = env.OTP_KV, isTest = TEST_PHONES.indexOf(phone) >= 0;
  var slot = Math.floor(Date.now() / OTP_SLOT_MS);

  if (body.action === 'send') {
    if (kv) {
      var gapAt = Number(await kv.get('gap:' + phone)) || 0;
      if (Date.now() - gapAt < RESEND_GAP_SEC * 1000) return json({ ok: false, message: '잠시 후 다시 받아주세요' });
      var dayKey = 'day:' + phone + ':' + kstDay();
      var sent = Number(await kv.get(dayKey)) || 0;
      if (sent >= DAILY_LIMIT && !isTest) return json({ ok: false, message: '오늘 인증 요청이 너무 많아요. 카카오톡으로 문의해 주세요' });
      await kv.put('gap:' + phone, String(Date.now()), { expirationTtl: 60 });
      await kv.put(dayKey, String(sent + 1), { expirationTtl: 21600 });
      await kv.delete('try:' + phone);
    }
    var code = await codeFor(env.OTP_SECRET, phone, slot);
    var smsText = '[크크디] 인증번호는 ' + code + ' 입니다.';
    // 시험 /50n에서 온 요청에만: 안드로이드 크롬 자동 입력(WebOTP)용 끝 줄. 실제 폼(/50·/56) 문자는 그대로예요. (65바이트라 단문)
    if (body.form === '50n' && /^[a-z0-9.-]{4,80}$/.test(String(body.host || '')) && /(xn--2z1bn23ca\.com|ccd-site\.pages\.dev)$/.test(String(body.host))) smsText += '\n@' + body.host + ' #' + code;
    var ok = await solapiSend(env, phone, smsText);
    if (!ok) return json({ ok: false, message: '인증번호를 보내지 못했어요. 번호를 확인해 주세요' });
    return json({ ok: true });
  }

  if (body.action === 'verify') {
    var tk = 'try:' + phone;
    if (kv) {
      var tries = Number(await kv.get(tk)) || 0;
      if (tries >= MAX_TRIES) return json({ ok: false, message: '입력 횟수를 넘었어요. 다시 받아주세요' });
    }
    var given = String(body.code || '');
    var good = (await codeFor(env.OTP_SECRET, phone, slot)) === given || (await codeFor(env.OTP_SECRET, phone, slot - 1)) === given;
    if (!good) {
      if (kv) await kv.put(tk, String((Number(await kv.get(tk)) || 0) + 1), { expirationTtl: 600 });
      return json({ ok: false, message: '인증번호가 맞지 않아요' });
    }
    if (kv) await kv.delete(tk);
    return json({ ok: true, token: await makeToken(env.OTP_SECRET, phone) });
  }
  return json({ ok: false, message: '잘못된 요청이에요' });
}
export async function onRequest() { return json({ ok: false, message: '잘못된 요청이에요' }, 405); }
