// Password page for the whole site. The password is the SITE_PASSWORD
// environment variable in Vercel; change it there and redeploy.
const COOKIE = 'mrg_access';
const DAYS = 30;
const OPEN = ['/favicon.ico', '/favicon-32.png', '/apple-touch-icon.png', '/icon-512.png'];

// Phones can add spaces or swap dashes and quotes for "smart" ones.
const tidy = s => (s || '').normalize('NFKC').trim()
  .replace(/[\u2010-\u2015\u2212-]+/g, '-').replace(/[\u2018\u2019]/g, "'").replace(/[\u201c\u201d]/g, '"');

async function sign(text, secret) {
  const enc = new TextEncoder();
  const key = await crypto.subtle.importKey('raw', enc.encode(secret), { name: 'HMAC', hash: 'SHA-256' }, false, ['sign']);
  const sig = new Uint8Array(await crypto.subtle.sign('HMAC', key, enc.encode(text)));
  return [...sig].map(b => b.toString(16).padStart(2, '0')).join('');
}

async function hasAccess(request, password) {
  const m = (request.headers.get('cookie') || '').match(new RegExp('(?:^|; *)' + COOKIE + '=(\\d+)\\.([0-9a-f]{64})(?:;|$)'));
  return !!m && Number(m[1]) > Date.now() && (await sign(m[1], password)) === m[2];
}

export default async function middleware(request) {
  const url = new URL(request.url);
  if (OPEN.includes(url.pathname)) return;

  const password = tidy(process.env.SITE_PASSWORD);
  if (!password) return page('No password has been set for this site yet.', 503);

  if (request.method === 'POST') {
    const typed = tidy(new URLSearchParams(await request.text()).get('password'));
    if ((await sign(typed, password)) !== (await sign(password, password))) {
      return page('That password isn’t right. Try again.', 401);
    }
    const expires = String(Date.now() + DAYS * 864e5);
    return new Response(null, {
      status: 303,
      headers: {
        Location: url.href,
        'Cache-Control': 'no-store',
        'Set-Cookie': `${COOKIE}=${expires}.${await sign(expires, password)}; Path=/; Max-Age=${DAYS * 86400}; HttpOnly; Secure; SameSite=Lax`,
      },
    });
  }

  if (await hasAccess(request, password)) return; // show the site
  return page('', 401);
}

function page(error, status) {
  return new Response(`<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex">
<link rel="icon" href="/favicon.ico" sizes="any"><link rel="apple-touch-icon" href="/apple-touch-icon.png">
<title>Midjourney Reference Guide</title>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600&display=swap" rel="stylesheet">
<style>
:root{color-scheme:light dark;--bg:light-dark(#efeff1,#121214);--sheet:light-dark(#fff,#1c1c20);--soft:light-dark(#f3f4f7,#25262b);--ink:light-dark(#1a1b1f,#eceef2);--mute:light-dark(#6b6e78,#9a9da7);--edge:light-dark(#8a8d96,#70737d);--err:light-dark(#b3261e,#ff9c94)}
*{box-sizing:border-box}
body{margin:0;min-height:100vh;min-height:100svh;display:grid;place-items:center;padding:20px;background:var(--bg);color:var(--ink);font:300 16px/1.5 Inter,"Helvetica Neue",Helvetica,Arial,sans-serif}
main{width:100%;max-width:400px;background:var(--sheet);border-radius:22px;padding:32px 28px}
i{display:inline-grid;place-items:center;height:26px;padding:0 8px;border-radius:7px;background:var(--ink);color:var(--bg);font:600 12px/1 Inter,sans-serif}
h1{font-weight:500;font-size:28px;line-height:1.1;letter-spacing:-.02em;margin:18px 0 8px}
p{color:var(--mute);margin:0 0 22px}
label{display:block;font-weight:500;font-size:14px;margin-bottom:6px}
input[name]{width:100%;height:48px;padding:0 14px;border:1px solid var(--edge);border-radius:12px;background:var(--soft);color:var(--ink);font:400 16px Inter,sans-serif}
.show{display:flex;align-items:center;gap:8px;min-height:44px;font-weight:400;margin:0;cursor:pointer}
.show input{width:18px;height:18px;margin:0;accent-color:var(--ink)}
button{width:100%;height:48px;margin-top:8px;border:0;border-radius:12px;background:var(--ink);color:var(--bg);font:500 16px Inter,sans-serif;cursor:pointer}
.err{color:var(--err);font-weight:400;margin:8px 0 0}
:focus-visible{outline:2px solid var(--ink);outline-offset:3px}
</style>
</head>
<body>
<main>
<i aria-hidden="true">MRG</i>
<h1>Midjourney Reference Guide</h1>
<p>Enter the password to view the site.</p>
<form method="post">
<label for="pw">Password</label>
<input id="pw" name="password" type="password" required autofocus autocomplete="current-password" autocapitalize="none" autocorrect="off" spellcheck="false"${error ? ' aria-invalid="true" aria-describedby="err"' : ''}>
${error ? `<p class="err" id="err" role="alert">${error}</p>` : ''}
<label class="show"><input type="checkbox" onchange="pw.type=this.checked?'text':'password'">Show password</label>
<button type="submit">Enter</button>
</form>
</main>
</body>
</html>`, {
    status,
    headers: { 'Content-Type': 'text/html; charset=utf-8', 'Cache-Control': 'no-store' },
  });
}
