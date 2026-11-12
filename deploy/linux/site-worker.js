// Cloudflare Worker — публичный адрес сайта через Cloudflare (решение 2026-11-13).
//
// Зачем: российский хостинг теряет ответы части зарубежных сетей (VPN-выходы в
// дата-центрах Европы): SYN доходит, SYN-ACK обратно — нет. Через Cloudflare клиент
// говорит с Cloudflare (доступен из РФ и через любой VPN), а тот — с нашим сервером.
//
// Cloudflare → Workers & Pages → Create Worker → вставить код → Deploy.
// На сервере в .env добавить хост воркера: ALLOWED_HOSTS=…,<имя>.<аккаунт>.workers.dev
// и CSRF_TRUSTED_ORIGINS=…,https://<имя>.<аккаунт>.workers.dev; перезапустить vc-platform.
const ORIGIN = 'https://193-109-79-228.sslip.io';

export default {
  async fetch(request) {
    const url = new URL(request.url);
    const publicOrigin = `${url.protocol}//${url.host}`;
    const headers = new Headers(request.headers);
    // Django (USE_X_FORWARDED_HOST) строит ссылки и проверяет CSRF по публичному хосту.
    headers.set('X-Forwarded-Host', url.host);
    headers.set('X-Forwarded-Proto', 'https');
    const client = request.headers.get('CF-Connecting-IP');
    if (client) headers.set('X-Real-IP', client);
    const hasBody = !['GET', 'HEAD'].includes(request.method);
    const response = await fetch(new URL(url.pathname + url.search, ORIGIN), {
      method: request.method, headers, body: hasBody ? request.body : null, redirect: 'manual',
    });
    const out = new Response(response.body, response);
    const location = out.headers.get('Location');
    if (location && location.startsWith(ORIGIN)) {
      out.headers.set('Location', publicOrigin + location.slice(ORIGIN.length));
    }
    return out;
  },
};
