from datetime import date, timedelta

from compliance import (
    evaluate_device,
    get_compliance_status,
    needs_refresh,
    recommend_remediation
)

TODAY = date(2026, 12, 1)


def make_device(**changes):

    device = {
        "device_type": "Laptop",
        "os_name": "Windows",
        "os_major": 11,
        "encrypted": 1,
        "mfa_enrolled": 1,
        "status": "In Use",
        "purchase_date": "2025-01-01",
        "last_checkin": "2026-11-25"
    }

    device.update(changes)

    return device


def test_compliant_device():

    device = make_device()

    assert evaluate_device(device, TODAY) == []
    assert get_compliance_status(
        device, TODAY
    ) == "Compliant"


def test_outdated_windows():

    device = make_device(os_major=10)

    assert "Outdated operating system" in (
        evaluate_device(device, TODAY)
    )


def test_outdated_macos():

    device = make_device(
        os_name="macOS",
        os_major=13
    )

    assert "Outdated operating system" in (
        evaluate_device(device, TODAY)
    )


def test_outdated_ios():

    device = make_device(
        device_type="Phone",
        os_name="iOS",
        os_major=16
    )

    assert "Outdated operating system" in (
        evaluate_device(device, TODAY)
    )


def test_encryption_disabled():

    device = make_device(encrypted=0)

    assert "Encryption disabled" in (
        evaluate_device(device, TODAY)
    )


def test_mfa_disabled():

    device = make_device(mfa_enrolled=0)

    assert "MFA not enabled" in (
        evaluate_device(device, TODAY)
    )


def test_stale_checkin():

    device = make_device(
        last_checkin="2026-09-01"
    )

    assert "Stale device check-in" in (
        evaluate_device(device, TODAY)
    )


def test_checkin_boundary():

    device = make_device(
        last_checkin=(
            TODAY - timedelta(days=30)
        ).isoformat()
    )

    assert evaluate_device(device, TODAY) == []


def test_unused_yubikey():

    device = make_device(
        device_type="YubiKey",
        last_checkin="2025-01-01"
    )

    assert "YubiKey unused for over 365 days" in (
        evaluate_device(device, TODAY)
    )


def test_active_yubikey():

    device = make_device(
        device_type="YubiKey"
    )

    assert evaluate_device(device, TODAY) == []


def test_retired_device():

    device = make_device(
        status="Retired",
        encrypted=0
    )

    assert evaluate_device(device, TODAY) == []

    assert get_compliance_status(
        device, TODAY
    ) == "Not Assessed"


def test_in_stock_device():

    device = make_device(
        status="In Stock"
    )

    assert get_compliance_status(
        device, TODAY
    ) == "Not Assessed"


def test_hardware_refresh_due():

    device = make_device(
        purchase_date="2021-01-01"
    )

    assert needs_refresh(device, TODAY)


def test_hardware_refresh_not_due():

    device = make_device()

    assert not needs_refresh(device, TODAY)


def test_retired_hardware_refresh():

    device = make_device(
        status="Retired",
        purchase_date="2021-01-01"
    )

    assert not needs_refresh(device, TODAY)


def test_multiple_security_issues():

    device = make_device(
        os_major=10,
        encrypted=0,
        mfa_enrolled=0,
        last_checkin="2026-09-01"
    )

    issues = evaluate_device(device, TODAY)

    assert len(issues) == 4

    assert get_compliance_status(
        device, TODAY
    ) == "Non-compliant"


def test_remediation_recommendations():

    issues = [
        "Encryption disabled",
        "MFA not enabled"
    ]

    result = recommend_remediation(issues)

    assert "Enable approved device encryption" in result
    assert "Enroll the assigned user in MFA" in result
