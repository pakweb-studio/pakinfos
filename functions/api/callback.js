// Step 2 of GitHub login: exchanges the code for a token and hands it to the Decap admin window.
function page(message, content) {
  const body = `<!doctype html><html><body><script>
(function () {
  function receive(e) {
    window.opener.postMessage('authorization:github:${message}:' + ${JSON.stringify(JSON.stringify(content))}, e.origin);
  }
  window.addEventListener('message', receive, false);
  window.opener.postMessage('authorizing:github', '*');
})();
</script><p>Signing in... you can close this window if it does not close by itself.</p></body></html>`;
  return new Response(body, {
    headers: {
      "Content-Type": "text/html; charset=utf-8",
      "Set-Cookie": "oauth_state=; HttpOnly; Secure; SameSite=Lax; Path=/api; Max-Age=0",
    },
  });
}

export async function onRequest(context) {
  const { request, env } = context;
  const url = new URL(request.url);
  const code = url.searchParams.get("code");
  const state = url.searchParams.get("state");
  const cookie = request.headers.get("Cookie") || "";
  const saved = (cookie.match(/(?:^|;\s*)oauth_state=([^;]+)/) || [])[1];

  if (!code || !state || !saved || state !== saved) {
    return page("error", { message: "Login check failed. Please close this window and try again." });
  }
  try {
    const res = await fetch("https://github.com/login/oauth/access_token", {
      method: "POST",
      headers: { "Content-Type": "application/json", Accept: "application/json", "User-Agent": "pakinfos-admin" },
      body: JSON.stringify({
        client_id: env.GITHUB_CLIENT_ID,
        client_secret: env.GITHUB_CLIENT_SECRET,
        code: code,
      }),
    });
    const data = await res.json();
    if (data.error || !data.access_token) {
      return page("error", { message: data.error_description || data.error || "GitHub did not return a token." });
    }
    return page("success", { token: data.access_token, provider: "github" });
  } catch (err) {
    return page("error", { message: "Could not reach GitHub. Please try again." });
  }
}
