/* 업체 소개 시험 페이지 만들기: node _build/vendors.mjs 자료.json 결과폴더. 실제 주소는 functions/vendors/index.js가 만든다.
 * 이름이 든 자료와 결과는 이 저장소(공개)에 넣지 않는다. */
import fs from 'node:fs';
import { render } from './vendors-page.mjs';
const d = JSON.parse(fs.readFileSync(process.argv[2], 'utf8')), out = process.argv[3];
const h = render({ vendors: d.vendors, period: d.period, test: true });
if (!h) throw new Error('실을 업체가 없어요');
fs.mkdirSync(out, { recursive: true }); fs.writeFileSync(out + '/index.html', h); console.log('ok', out);
