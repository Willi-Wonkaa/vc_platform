// Cloudflare Worker — прокси для Telegram Bot API (хостер блокирует api.telegram.org).
// Cloudflare → Workers & Pages → Create → Worker → вставить этот код → Deploy.
// Затем в .env на сервере: TG_API_URL=https://<имя>.<аккаунт>.workers.dev
// Пропускает только пути Bot API (/bot<token>/<method> и /file/bot<token>/...),
// поэтому чужим открытым прокси он не станет.
export default {
  async fetch(request) {
    const url = new URL(request.url);
    if (!/^\/(file\/)?bot\d+:[\w-]+\//.test(url.pathname)) {
      return new Response('Not found', { status: 404 });
    }
    url.hostname = 'api.telegram.org';
    url.protocol = 'https:';
    url.port = '';
    return fetch(new Request(url, request));
  },
};
