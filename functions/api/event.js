/**
 * 시안 방문 이벤트 수집 (GA4 대체/보조).
 * POST /api/event  { e, sid, t, p, path, ts }
 * 실제 저장은 Cloudflare 로그(Workers Logs)로 남기고, 응답은 204.
 * 계약 후에는 GA4 측정 ID를 넣고 이 엔드포인트는 보조로 쓰면 된다.
 */
export async function onRequestPost(context) {
  const { request } = context;
  try {
    const body = await request.json();
    const name = String(body.e || "").slice(0, 40);
    const sid = String(body.sid || "").slice(0, 40);
    if (name) {
      console.log("preview_event", JSON.stringify({
        e: name,
        sid,
        type: String(body.t || "").slice(0, 20),
        p: body.p && typeof body.p === "object" ? body.p : {},
        path: String(body.path || "").slice(0, 120),
        ts: Number(body.ts) || Date.now(),
        ua: (request.headers.get("user-agent") || "").slice(0, 120),
        country: request.headers.get("cf-ipcountry") || "",
      }));
    }
  } catch (err) {
    // 조용히 무시 (트래킹 실패가 페이지를 막지 않게)
  }
  return new Response(null, { status: 204, headers: { "cache-control": "no-store" } });
}

export async function onRequest() {
  return new Response(JSON.stringify({ ok: true }), {
    status: 200,
    headers: { "content-type": "application/json", "cache-control": "no-store" },
  });
}
