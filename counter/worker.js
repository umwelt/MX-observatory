// Optional aggregate counter. No visitor IDs, cookies, or stored request metadata.
// Deploy with a D1 binding named COUNTS; see counter/README.md.
const ORIGIN = "https://umwelt.github.io";
export default {
  async fetch(request, env) {
    const headers = {"Access-Control-Allow-Origin": ORIGIN, "Vary":"Origin", "Cache-Control":"no-store", "Content-Type":"application/json"};
    const url = new URL(request.url);
    if (url.pathname !== "/visit" || request.method !== "POST" || request.headers.get("Origin") !== ORIGIN) {
      return new Response(null, {status:403,headers});
    }
    try {
      const day = new Date().toISOString().slice(0,10);
      await env.COUNTS.prepare("INSERT INTO daily_counts(day, views) VALUES (?, 1) ON CONFLICT(day) DO UPDATE SET views=views+1").bind(day).run();
      return new Response('{"ok":true}',{headers});
    } catch {
      return new Response('{"ok":false}',{status:503,headers});
    }
  }
};
