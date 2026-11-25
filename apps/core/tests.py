from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from accounts.models import Department
from core.bootstrap import ensure_reference_data
from core.constants import ROLE_DEPARTMENT, Roles

User = get_user_model()


class HealthAndAccessTests(TestCase):
    def setUp(self):
        ensure_reference_data()
        self.user = User.objects.create_user(
            username="board-user",
            password="IrDemo@2026",
            role=Roles.SUPER_ADMIN,
            department=Department.objects.get(code=ROLE_DEPARTMENT[Roles.SUPER_ADMIN]),
            is_superuser=True,
            is_staff=True,
        )

    def test_health_endpoint_is_public(self):
        response = self.client.get(reverse("health"))
        self.assertEqual(response.status_code, 200)

    def test_analytics_requires_login(self):
        response = self.client.get(reverse("core:analytics"))
        self.assertEqual(response.status_code, 302)
        self.assertIn("/login/", response["Location"])

    def test_analytics_renders_for_authenticated_board_user(self):
        self.client.login(username="board-user", password="IrDemo@2026")
        response = self.client.get(reverse("core:analytics"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Assembly")
        self.assertContains(response, "Waiting")
        self.assertContains(response, "Testing")
