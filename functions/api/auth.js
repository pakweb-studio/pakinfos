// Step 1 of GitHub login for the /admin panel (Cloudflare Pages Function, free).
// Needs two secrets in Cloudflare: GITHUB_CLIENT_ID and GITHUB_CLIENT_SECRET (see SETUP-GUIDE.md).
export async function onRequest(context) {
  const { request, env } = context;
  if (!env.GITHUB_CLIENT_ID) {
    return new Response("GITHUB_CLIENT_ID is not set in Cloudflare Pages settings.", { status: 500 });
  }
  const url = new URL(request.url);
  const state = crypto.randomUUID();
  const params = new URLSearchParams({
    client_id: env.GITHUB_CLIENT_ID,
    redirect_uri: url.origin + "/api/callback",
    scope: "repo,user",
    state: state,
  });
  return new Response(null, {
    status: 302,
    headers: {
      Location: "https://github.com/login/oauth/authorize?" + params.toString(),
      "Set-Cookie": "oauth_state=" + state + "; HttpOnly; Secure; SameSite=Lax; Path=/api; Max-Age=600",
    },
  });
}
