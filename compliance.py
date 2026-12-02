"""
IT Asset and Endpoint Compliance Engine.

Simulates enterprise endpoint security policies
using synthetic device and employee data.
"""

from datetime import date, datetime


# Security policy configuration

MIN_OS = {
    "Windows": 11,
    "iOS": 17,
    "macOS": 14
}

CHECKIN_LIMIT_DAYS = 30
YUBIKEY_LIMIT_DAYS = 365
REFRESH_AGE_YEARS = 4


def to_date(value):
    """Convert a date value into a Python date object."""

    if isinstance(value, datetime):
        return value.date()

    if isinstance(value, date):
        return value

    return date.fromisoformat(str(value)[:10])


def evaluate_device(device, today=None):
    """Evaluate a device against simulated security policies."""

    today = today or date.today()

    # Only assess devices currently in use
    if device["status"] != "In Use":
        return []

    issues = []

    # Security token compliance
    if device["device_type"] == "YubiKey":

        days_since_use = (
            today - to_date(device["last_checkin"])
        ).days

        if days_since_use > YUBIKEY_LIMIT_DAYS:
            issues.append(
                "YubiKey unused for over 365 days"
            )

        return issues

    # Operating system compliance
    os_name = device["os_name"]
    os_major = device["os_major"]

    if os_name in MIN_OS:

        if os_major < MIN_OS[os_name]:
            issues.append(
                "Outdated operating system"
            )

    # Encryption compliance
    if not device["encrypted"]:
        issues.append("Encryption disabled")

    # Multi-factor authentication compliance
    if not device["mfa_enrolled"]:
        issues.append("MFA not enabled")

    # Device check-in compliance
    days_since_checkin = (
        today - to_date(device["last_checkin"])
    ).days

    if days_since_checkin > CHECKIN_LIMIT_DAYS:
        issues.append("Stale device check-in")

    return issues


def needs_refresh(device, today=None):
    """Identify assets that have reached replacement age."""

    today = today or date.today()

    if device["status"] == "Retired":
        return False

    age_days = (
        today - to_date(device["purchase_date"])
    ).days

    return age_days >= REFRESH_AGE_YEARS * 365


def get_compliance_status(device, today=None):
    """Return the overall compliance classification."""

    if device["status"] != "In Use":
        return "Not Assessed"

    if evaluate_device(device, today):
        return "Non-compliant"

    return "Compliant"


def recommend_remediation(issues):
    """Generate recommended actions for security issues."""

    actions = {
        "Outdated operating system":
            "Upgrade to an approved OS version",

        "Encryption disabled":
            "Enable approved device encryption",

        "MFA not enabled":
            "Enroll the assigned user in MFA",

        "Stale device check-in":
            "Investigate connectivity and device enrollment",

        "YubiKey unused for over 365 days":
            "Review security token assignment and usage"
    }

    return "; ".join(
        actions.get(issue, "Investigate security issue")
        for issue in issues
    )
