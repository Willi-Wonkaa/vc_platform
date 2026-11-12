"""Сайт за Cloudflare Worker (site-worker.js): публичный хост приходит в X-Forwarded-Host,
вход (POST с CSRF) работает, ссылки и редиректы — на публичный адрес, а не на origin."""
from django.test import Client, TestCase, override_settings
from django.urls import reverse

from . import factories as f

PUBLIC = 'vc.example.workers.dev'


@override_settings(ALLOWED_HOSTS=['193-109-79-228.sslip.io', PUBLIC],
                   CSRF_TRUSTED_ORIGINS=[f'https://{PUBLIC}'], USE_X_FORWARDED_HOST=True,
                   SECURE_SSL_REDIRECT=False)
class BehindCloudflareWorkerTests(TestCase):
    headers = {'HTTP_HOST': '193-109-79-228.sslip.io', 'HTTP_X_FORWARDED_HOST': PUBLIC,
               'HTTP_X_FORWARDED_PROTO': 'https'}

    def test_login_with_csrf_through_worker(self):
        user = f.make_user(login='proxy_user')
        user.set_password('Str0ng!pass'); user.save()
        client = Client(enforce_csrf_checks=True)
        page = client.get(reverse('login'), **self.headers)
        self.assertEqual(page.status_code, 200)
        token = client.cookies['csrftoken'].value
        response = client.post(reverse('login'), {'login': 'proxy_user', 'password': 'Str0ng!pass',
                                                  'csrfmiddlewaretoken': token},
                               HTTP_ORIGIN=f'https://{PUBLIC}', HTTP_REFERER=f'https://{PUBLIC}/login/', **self.headers)
        self.assertEqual(response.status_code, 302)
        self.assertNotIn('193-109-79-228', response['Location'])

    def test_absolute_links_use_public_host(self):
        request = Client().get(reverse('login'), **self.headers).wsgi_request
        self.assertEqual(request.get_host(), PUBLIC)
