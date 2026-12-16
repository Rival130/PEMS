from django.conf import settings
from django.contrib.auth.models import User
from django.contrib.sessions.models import Session
from django.test import TestCase
from django.urls import reverse


class AuthenticationTests(TestCase):
    def setUp(self):
        self.username = 'testadmin'
        self.password = 'SecurePass123!'
        self.user = User.objects.create_user(
            username=self.username,
            password=self.password,
            email='admin@example.com',
        )
        self.protected_urls = [
            reverse('dashboard'),
            reverse('fornesador_list'),
            reverse('armazen_list'),
            reverse('materiaprima_list'),
            reverse('transportasaun_list'),
            reverse('container_list'),
            reverse('operasional_list'),
            reverse('exportasaun_list'),
            reverse('relatorio_list'),
            reverse('grafiku'),
        ]

    def test_unauthenticated_root_redirects_to_login(self):
        response = self.client.get(reverse('dashboard'))
        self.assertRedirects(response, f"{reverse('login')}?next={reverse('dashboard')}")

    def test_unauthenticated_internal_pages_redirect_to_login(self):
        for url in self.protected_urls:
            response = self.client.get(url)
            self.assertRedirects(response, f"{reverse('login')}?next={url}")

    def test_login_page_renders_properly(self):
        response = self.client.get(reverse('login'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'core/login.html')
        self.assertContains(response, 'name="csrfmiddlewaretoken"')
        self.assertContains(response, 'name="username"')
        self.assertContains(response, 'name="password"')
        self.assertContains(response, 'id="togglePassword"')

    def test_login_with_empty_fields_shows_validation_errors(self):
        response = self.client.post(reverse('login'), {'username': '', 'password': ''})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Please enter your username.')
        self.assertContains(response, 'Please enter your password.')
        self.assertFalse(response.wsgi_request.user.is_authenticated)

    def test_login_with_invalid_credentials_shows_error(self):
        response = self.client.post(reverse('login'), {
            'username': self.username,
            'password': 'wrongpassword',
        })
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Invalid username or password. Please try again.')
        self.assertFalse(response.wsgi_request.user.is_authenticated)

    def test_login_with_valid_credentials_redirects_to_dashboard(self):
        response = self.client.post(reverse('login'), {
            'username': self.username,
            'password': self.password,
        }, follow=True)
        self.assertRedirects(response, reverse('dashboard'))
        self.assertTrue(response.wsgi_request.user.is_authenticated)
        self.assertContains(response, self.username)
        self.assertContains(response, 'Logout')

    def test_login_respects_safe_next_url_and_blocks_unsafe_next_url(self):
        safe_next = reverse('fornesador_list')
        response = self.client.post(
            f"{reverse('login')}?next={safe_next}",
            {'username': self.username, 'password': self.password},
        )
        self.assertRedirects(response, safe_next)

        self.client.logout()
        response_unsafe = self.client.post(
            f"{reverse('login')}?next=https://evil.example.com/phish",
            {'username': self.username, 'password': self.password},
        )
        self.assertRedirects(response_unsafe, reverse('dashboard'))

    def test_authenticated_user_accessing_login_redirects_to_dashboard(self):
        self.client.login(username=self.username, password=self.password)
        response = self.client.get(reverse('login'))
        self.assertRedirects(response, reverse('dashboard'))

    def test_authenticated_user_can_access_all_internal_pages(self):
        self.client.login(username=self.username, password=self.password)
        for url in self.protected_urls:
            response = self.client.get(url)
            self.assertEqual(response.status_code, 200, f"Failed for {url}")

    def test_logout_post_clears_session_and_redirects_to_login(self):
        self.client.login(username=self.username, password=self.password)
        response = self.client.post(reverse('logout'), follow=True)
        self.assertRedirects(response, reverse('login'))
        self.assertFalse(response.wsgi_request.user.is_authenticated)
        self.assertContains(response, 'You have been logged out successfully.')

        dashboard_response = self.client.get(reverse('dashboard'))
        self.assertRedirects(dashboard_response, f"{reverse('login')}?next={reverse('dashboard')}")

    def test_logout_get_does_not_logout_authenticated_user(self):
        self.client.login(username=self.username, password=self.password)
        response = self.client.get(reverse('logout'))
        self.assertRedirects(response, reverse('dashboard'))
        dashboard_response = self.client.get(reverse('dashboard'))
        self.assertEqual(dashboard_response.status_code, 200)

    def test_logout_completely_invalidates_session_in_db_and_replayed_cookie(self):
        self.client.login(username=self.username, password=self.password)
        old_session_key = self.client.session.session_key
        self.assertIsNotNone(old_session_key)
        self.assertTrue(Session.objects.filter(session_key=old_session_key).exists())

        logout_response = self.client.post(reverse('logout'))
        self.assertRedirects(logout_response, reverse('login'))
        # Session must be deleted from database
        self.assertFalse(Session.objects.filter(session_key=old_session_key).exists())
        # Session cookie must be cleared/expired in response
        self.assertIn(settings.SESSION_COOKIE_NAME, logout_response.cookies)
        self.assertEqual(logout_response.cookies[settings.SESSION_COOKIE_NAME].value, '')

        # Replaying the old session key manually must not grant access
        self.client.cookies[settings.SESSION_COOKIE_NAME] = old_session_key
        for url in self.protected_urls:
            response = self.client.get(url)
            self.assertRedirects(response, f"{reverse('login')}?next={url}")

    def test_no_cache_headers_on_protected_and_auth_pages(self):
        # Unauthenticated login page
        login_resp = self.client.get(reverse('login'))
        self.assertEqual(
            login_resp.headers.get('Cache-Control'),
            'no-store, no-cache, must-revalidate, max-age=0, private',
        )
        self.assertEqual(login_resp.headers.get('Pragma'), 'no-cache')
        self.assertEqual(login_resp.headers.get('Expires'), '0')

        # Authenticated protected pages
        self.client.login(username=self.username, password=self.password)
        for url in self.protected_urls:
            resp = self.client.get(url)
            self.assertEqual(resp.status_code, 200)
            self.assertEqual(
                resp.headers.get('Cache-Control'),
                'no-store, no-cache, must-revalidate, max-age=0, private',
                f"Missing no-store Cache-Control on {url}",
            )
            self.assertEqual(resp.headers.get('Pragma'), 'no-cache')
            self.assertEqual(resp.headers.get('Expires'), '0')

    def test_bfcache_pageshow_protection_present_on_protected_pages(self):
        self.client.login(username=self.username, password=self.password)
        resp = self.client.get(reverse('dashboard'))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'pageshow')
        self.assertContains(resp, 'event.persisted')
        self.assertContains(resp, 'window.location.reload()')

    def test_logout_confirmation_modal_present_on_protected_pages(self):
        self.client.login(username=self.username, password=self.password)
        resp = self.client.get(reverse('dashboard'))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'id="logoutConfirmModal"')
        self.assertContains(resp, 'Are you sure you want to log out?')
        logout_url = reverse('logout')
        self.assertContains(resp, f'action="{logout_url}"')
