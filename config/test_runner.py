"""Discover tests from installed project apps (apps/ on sys.path)."""

from django.apps import apps
from django.test.runner import DiscoverRunner

PROJECT_APPS = (
    "accounts",
    "audit",
    "core",
    "jobcards",
    "machines",
    "notifications",
    "reports",
    "rework",
    "workflow",
)


class ProjectTestRunner(DiscoverRunner):
    """`manage.py test` with no labels runs every project app suite."""

    def build_suite(self, test_labels=None, **kwargs):
        labels = list(test_labels or [])
        if not labels:
            installed = {config.name for config in apps.get_app_configs()}
            labels = [name for name in PROJECT_APPS if name in installed]
        return super().build_suite(labels, **kwargs)
