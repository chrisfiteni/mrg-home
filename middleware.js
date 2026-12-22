export default function middleware(request) {
  const password = process.env.SITE_PASSWORD;
  const [type, encoded] = (request.headers.get('authorization') || '').split(' ');

  if (password && type === 'Basic' && encoded) {
    try {
      const login = atob(encoded);
      if (login.slice(login.indexOf(':') + 1) === password) return; // correct: show the site
    } catch {}
  }

  return new Response('Password required', {
    status: 401,
    headers: { 'WWW-Authenticate': 'Basic realm="Midjourney Reference Guide"' },
  });
}
