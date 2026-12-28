"""Reconcile only explicitly selected, active administrative warnings."""

import logging

from .const import DISMISS, ISSUE_DOMAIN, MODE, OPTION_IDS, RESTORE

_LOGGER = logging.getLogger(__name__)


def reconcile(registry, options, current_version):
    """Run on the Home Assistant event loop; do not modify any other issues."""
    mode = options.get(MODE)
    if mode not in (DISMISS, RESTORE):
        return 0
    changes = 0
    for option, issue_id in OPTION_IDS.items():
        if options.get(option) is not True:
            continue
        issue = registry.async_get_issue(ISSUE_DOMAIN, issue_id)
        if (
            issue is None
            or getattr(issue, "domain", None) != ISSUE_DOMAIN
            or getattr(issue, "issue_id", None) != issue_id
            or getattr(issue, "active", None) is not True
            or getattr(issue, "severity", None) != "warning"
            or getattr(issue, "is_fixable", None) is not False
            or not hasattr(issue, "dismissed_version")
        ):
            continue
        dismissed = issue.dismissed_version
        if dismissed is not None and not isinstance(dismissed, str):
            continue
        target = current_version if mode == DISMISS else None
        if dismissed == target:
            continue
        registry.async_ignore(ISSUE_DOMAIN, issue_id, mode == DISMISS)
        changes += 1
        _LOGGER.info("Administrative repair %s: %s", issue_id, mode)
    return changes
