from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.test import TestCase, override_settings
from django.urls import reverse

from accounts.models import Department
from core.bootstrap import ensure_reference_data
from core.constants import ROLE_DEPARTMENT, Roles

User = get_user_model()


class LoginSecurityTests(TestCase):
    def setUp(self):
        ensure_reference_data()
        cache.clear()
        self.password = "IrDemo@2026"
        self.user = User.objects.create_user(
            username="floor-login",
            password=self.password,
            role=Roles.ASSEMBLY,
            department=Department.objects.get(code=ROLE_DEPARTMENT[Roles.ASSEMBLY]),
        )

    def test_login_page_hides_demo_credentials_by_default(self):
        response = self.client.get(reverse("accounts:login"))
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, "IrDemo@2026")
        self.assertNotContains(response, "Temporary test logins")
        self.assertNotContains(response, "quick-login")

    def test_valid_login_redirects_to_dashboard(self):
        response = self.client.post(
            reverse("accounts:login"),
            {"username": "floor-login", "password": self.password},
        )
        self.assertEqual(response.status_code, 302)
        self.assertTrue(response["Location"].endswith("/") or "dashboard" in response["Location"] or response["Location"] == "/")

    def test_invalid_login_does_not_reveal_account_existence(self):
        response = self.client.post(
            reverse("accounts:login"),
            {"username": "floor-login", "password": "WrongPass!999"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Invalid username or password")
        self.assertNotContains(response, "does not exist")

    @override_settings(LOGIN_MAX_ATTEMPTS=3, LOGIN_LOCKOUT_SECONDS=900)
    def test_repeated_failures_trigger_lockout(self):
        url = reverse("accounts:login")
        for _ in range(3):
            self.client.post(url, {"username": "floor-login", "password": "WrongPass!999"})
        locked = self.client.post(url, {"username": "floor-login", "password": self.password})
        self.assertEqual(locked.status_code, 200)
        self.assertContains(locked, "Too many failed sign-in attempts")

    def test_logout_requires_post(self):
        self.client.login(username="floor-login", password=self.password)
        self.assertEqual(self.client.get(reverse("accounts:logout")).status_code, 405)
        response = self.client.post(reverse("accounts:logout"))
        self.assertEqual(response.status_code, 302)


class UserManagementTests(TestCase):
    def setUp(self):
        ensure_reference_data()
        self.admin = User.objects.create_user(
            username="admin-user",
            password="IrDemo@2026",
            role=Roles.ADMIN,
            department=Department.objects.get(code=ROLE_DEPARTMENT[Roles.ADMIN]),
            is_staff=True,
        )
        self.operator = User.objects.create_user(
            username="asm-user",
            password="IrDemo@2026",
            role=Roles.ASSEMBLY,
            department=Department.objects.get(code=ROLE_DEPARTMENT[Roles.ASSEMBLY]),
        )

    def test_operator_cannot_open_user_admin(self):
        self.client.login(username="asm-user", password="IrDemo@2026")
        self.assertEqual(self.client.get(reverse("accounts:users")).status_code, 403)

    def test_admin_can_open_user_list(self):
        self.client.login(username="admin-user", password="IrDemo@2026")
        page = self.client.get(reverse("accounts:users"))
        self.assertEqual(page.status_code, 200)
        self.assertContains(page, "asm-user")
