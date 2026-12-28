"""Test acknowledgement policies without a Home Assistant installation."""

import importlib
from pathlib import Path
import sys
import types
import unittest
from unittest.mock import Mock

PACKAGE = Path(__file__).resolve().parents[1] / "custom_components" / "ha_power_tools"
package = types.ModuleType("ha_power_tools")
package.__path__ = [str(PACKAGE)]
sys.modules["ha_power_tools"] = package
repairs = importlib.import_module("ha_power_tools.repairs")

VERSION = "2026.12.2"
OS = "unsupported_system_os"
SOFTWARE = "unsupported_system_software"


def issue(key, **kwargs):
    return types.SimpleNamespace(**({
        "domain": "hassio", "issue_id": key, "active": True,
        "severity": "warning", "is_fixable": False, "dismissed_version": None,
    } | kwargs))


class TestRepairs(unittest.TestCase):
    def setUp(self):
        self.registry = Mock()
        self.registry.async_get_issue.side_effect = lambda domain, key: self.issues.get(key)
        self.issues = {OS: issue(OS), SOFTWARE: issue(SOFTWARE)}

    def apply(self, options):
        return repairs.reconcile(self.registry, options, VERSION)

    def test_default_no_writes(self):
        self.assertEqual(self.apply({}), 0)
        self.registry.async_get_issue.assert_not_called()

    def test_report_no_writes_even_when_selected(self):
        self.assertEqual(self.apply({"mode": "report", "unsupported_os": True}), 0)
        self.registry.async_ignore.assert_not_called()

    def test_only_selected_warning(self):
        self.assertEqual(self.apply({"mode": "dismiss", "unsupported_os": True}), 1)
        self.registry.async_ignore.assert_called_once_with("hassio", OS, True)

    def test_critical_fixable_wrong_domain_and_inactive_untouched(self):
        for overrides in ({"severity": "critical"}, {"is_fixable": True},
                          {"domain": "other"}, {"active": False}, {"issue_id": "other"},
                          {"dismissed_version": 1}):
            with self.subTest(overrides=overrides):
                self.issues[OS] = issue(OS, **overrides)
                self.assertEqual(self.apply({"mode": "dismiss", "unsupported_os": True}), 0)
        self.registry.async_ignore.assert_not_called()

    def test_unrelated_warning_not_accessed(self):
        self.issues["unhealthy_system_docker"] = issue("unhealthy_system_docker")
        self.apply({"mode": "dismiss", "unsupported_os": True, "unsupported_software": True})
        self.assertEqual(self.registry.async_get_issue.call_count, 2)

    def test_current_dismissal_idempotent(self):
        self.issues[OS] = issue(OS, dismissed_version=VERSION)
        self.assertEqual(self.apply({"mode": "dismiss", "unsupported_os": True}), 0)
        self.registry.async_ignore.assert_not_called()

    def test_dismissal_reapplied_after_upgrade(self):
        self.issues[OS] = issue(OS, dismissed_version="2026.11.0")
        self.assertEqual(self.apply({"mode": "dismiss", "unsupported_os": True}), 1)

    def test_restore(self):
        self.issues[SOFTWARE] = issue(SOFTWARE, dismissed_version=VERSION)
        self.assertEqual(self.apply({"mode": "restore", "unsupported_software": True}), 1)
        self.registry.async_ignore.assert_called_once_with("hassio", SOFTWARE, False)

    def test_missing_issue_is_safe(self):
        self.issues = {}
        self.assertEqual(self.apply({"mode": "dismiss", "unsupported_os": True}), 0)
        self.registry.async_ignore.assert_not_called()

    def test_bad_options_are_safe(self):
        self.assertEqual(self.apply({"mode": "dismiss", "unsupported_os": "true"}), 0)
        self.assertEqual(self.apply({"mode": "bad", "unsupported_os": True}), 0)
        self.registry.async_ignore.assert_not_called()
