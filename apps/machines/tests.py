from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from accounts.models import Department
from core.bootstrap import ensure_reference_data
from core.constants import ROLE_DEPARTMENT, Roles
from machines.models import Machine
from machines.services import register_machine

User = get_user_model()


def planning_payload(suffix="A1"):
    return {
        "company": "Ingersoll Rand",
        "work_order": f"WO-{suffix}",
        "ccn": f"CCN-{suffix}",
        "model_description": "R90n Contact-Cooled Rotary 90 kW",
        "machine_type": "Rotary Screw",
        "calibration": "Standard",
        "test_report_bar": "7 Bar",
        "export_packing_required": "No",
        "customer_inspection": "No",
        "priority": "HIGH",
    }


class MachineRegistrationTests(TestCase):
    def setUp(self):
        ensure_reference_data()
        self.planning = User.objects.create_user(
            username="planner-reg",
            password="IrDemo@2026",
            role=Roles.PLANNING_DATA_ENTRY,
            department=Department.objects.get(code=ROLE_DEPARTMENT[Roles.PLANNING_DATA_ENTRY]),
        )

    def test_register_machine_creates_unique_machine_id(self):
        first = register_machine(planning_payload("100"), self.planning)
        second = register_machine(planning_payload("101"), self.planning)
        self.assertNotEqual(first.machine_id, second.machine_id)
        self.assertEqual(Machine.objects.count(), 2)

    def test_machine_list_requires_authentication(self):
        self.assertEqual(self.client.get(reverse("machines:list")).status_code, 302)
        self.client.login(username="planner-reg", password="IrDemo@2026")
        page = self.client.get(reverse("machines:list"))
        self.assertEqual(page.status_code, 200)
