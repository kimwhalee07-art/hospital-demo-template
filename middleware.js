import { SAMPLES } from "./functions/_samples.generated.js";

/**
 * Vercel Edge Middleware — /sample-* 48시간 미리보기 만료 검사
 * Cloudflare Pages 의 functions/_middleware.js 와 같은 규칙을 씁니다.
 *  - ?expired=1 로 만료 화면 확인
 *  - 만료 시 410 + 안내 화면
 */
export const config = { matcher: ["/sample-:path*"] };

export default function middleware(request) {
  const url = new URL(request.url);
  const m = url.pathname.match(/^\/(sample-[a-z0-9-]+)/i);
  if (!m) return next();

  const id = m[1].toLowerCase();
  const meta = SAMPLES[id];
  const expiresAt = meta ? meta.expiresAt : null;
  const name = meta ? meta.name : "";
  const forced = url.searchParams.get("expired") === "1";
  const expired = forced || (expiresAt ? Date.now() > Date.parse(expiresAt) : false);

  if (expired) {
    return new Response(expiredPage(name), {
      status: 410,
      headers: {
        "content-type": "text/html; charset=utf-8",
        "cache-control": "no-store",
        "x-robots-tag": "noindex, nofollow",
        "x-preview-state": "expired",
      },
    });
  }
  return next();
}

function next() {
  return new Response(null, { headers: { "x-middleware-next": "1" } });
}

function expiredPage(name) {
  const title = name ? name + " — 시안 만료" : "시안 만료";
  return `<!DOCTYPE html>
<html lang="ko"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<title>${title}</title>
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css">
<style>
*{box-sizing:border-box}
body{margin:0;min-height:100vh;display:flex;align-items:center;justify-content:center;padding:28px 22px;
background:#0E2A33;color:#EAF2F5;font-family:"Pretendard Variable",Pretendard,-apple-system,"Noto Sans KR",sans-serif;
line-height:1.65;-webkit-font-smoothing:antialiased}
.card{width:100%;max-width:420px;background:#123742;border:1px solid #1E4A57;border-radius:20px;padding:30px 26px 28px}
.mark{width:38px;height:38px;border-radius:11px;background:#0B4F6C;display:grid;place-items:center;margin-bottom:20px}
.mark svg{width:18px;height:18px;stroke:#fff;fill:none;stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round}
.eyebrow{font-size:11px;letter-spacing:.14em;text-transform:uppercase;color:#7FD6C0;margin:0 0 8px}
h1{font-size:22px;line-height:1.45;letter-spacing:-.03em;margin:0 0 10px;font-weight:700}
p{font-size:13.5px;color:#A9C2CA;margin:0 0 8px}
ul{list-style:none;padding:0;margin:18px 0 22px;border-top:1px solid #1E4A57;padding-top:16px}
li{font-size:13px;color:#CFE0E6;padding:5px 0;display:flex;gap:10px}
li span{color:#7C97A0;min-width:44px}
a.btn{display:flex;align-items:center;justify-content:center;height:48px;border-radius:12px;background:#fff;color:#0E2A33;
text-decoration:none;font-weight:650;font-size:14px}
.foot{margin-top:16px;font-size:11px;color:#6F8C96}
</style></head>
<body><div class="card">
<div class="mark"><svg viewBox="0 0 24 24"><path d="M6 11V8a6 6 0 0 1 12 0v3"/><rect x="4.5" y="11" width="15" height="9.5" rx="2.4"/></svg></div>
<p class="eyebrow">Preview expired</p>
<h1>이 시안은 48시간<br>미리보기였습니다</h1>
<p>정식 홈페이지로 열려면 아래로 연락 주세요. 같은 정보로 다시 시안을 만들어 드립니다.</p>
<ul>
<li><span>전화</span>010-0000-0000 <em style="font-style:normal;color:#7C97A0">(번호 등록 대기)</em></li>
<li><span>카톡</span>@컷포인트 <em style="font-style:normal;color:#7C97A0">(채널 등록 대기)</em></li>
</ul>
<a class="btn" href="mailto:?subject=%EC%8B%9C%EC%95%88%20%EC%9E%AC%EC%A0%9C%EC%9E%91%20%EB%AC%B8%EC%9D%98">정식 제작 문의하기</a>
<p class="foot">문의처는 정식 계약 시 실제 번호로 교체됩니다.</p>
</div></body></html>`;
}
