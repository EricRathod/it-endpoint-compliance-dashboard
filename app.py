"""
IT Asset & Endpoint Compliance Dashboard

Enterprise IT operations and simulated
Intune-style endpoint security reporting.
"""

import sqlite3
from datetime import date

import pandas as pd
import streamlit as st

from compliance import (
    evaluate_device,
    needs_refresh,
    recommend_remediation
)

from generate_data import DB, main


# Page configuration

st.set_page_config(
    page_title="IT Endpoint Compliance Dashboard",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)


# Generate database if unavailable

if not DB.exists():
    main()


# Load database records

@st.cache_data
def load_data(database_version):

    with sqlite3.connect(DB) as conn:

        devices = pd.read_sql_query("""
            SELECT
                d.*,
                COALESCE(u.name, 'Unassigned') AS owner,
                COALESCE(u.department, 'Unassigned') AS department,
                COALESCE(u.mfa_enrolled, 0) AS mfa_enrolled
            FROM devices d
            LEFT JOIN users u
                ON d.user_id = u.user_id
        """, conn)

        tickets = pd.read_sql_query("""
            SELECT
                t.*,
                u.department
            FROM tickets t
            JOIN users u
                ON t.user_id = u.user_id
        """, conn)

    return devices, tickets


devices, tickets = load_data(DB.stat().st_mtime_ns)

today = date.today()


# Apply security compliance rules

devices["issues"] = devices.apply(
    lambda row: evaluate_device(row.to_dict(), today),
    axis=1
)

devices["compliance_status"] = devices.apply(
    lambda row: (
        "Not Assessed"
        if row["status"] != "In Use"
        else "Non-compliant"
        if row["issues"]
        else "Compliant"
    ),
    axis=1
)

devices["refresh_due"] = devices.apply(
    lambda row: needs_refresh(row.to_dict(), today),
    axis=1
)

devices["issues_text"] = devices["issues"].apply(
    lambda issues: "; ".join(issues)
)

devices["recommended_action"] = devices["issues"].apply(
    recommend_remediation
)


# Dashboard header

st.title("🛡️ IT Asset & Endpoint Compliance Dashboard")

st.caption(
    "Enterprise IT Operations | Cybersecurity | "
    "Asset Management | IT Service Analytics"
)

st.info(
    "Educational simulation using synthetic enterprise data. "
    "This application does not connect to Microsoft Intune "
    "or real enterprise devices."
)


# Sidebar

st.sidebar.title("IT Management Center")

st.sidebar.header("Dashboard Filters")

departments = st.sidebar.multiselect(
    "Department",
    sorted(devices["department"].unique())
)

device_types = st.sidebar.multiselect(
    "Device Type",
    sorted(devices["device_type"].unique())
)

lifecycle = st.sidebar.multiselect(
    "Lifecycle Status",
    sorted(devices["status"].unique())
)

if departments:

    devices = devices[
        devices["department"].isin(departments)
    ]

    tickets = tickets[
        tickets["department"].isin(departments)
    ]

if device_types:

    devices = devices[
        devices["device_type"].isin(device_types)
    ]

if lifecycle:

    devices = devices[
        devices["status"].isin(lifecycle)
    ]

st.sidebar.divider()

st.sidebar.write("**Security Policy**")

st.sidebar.caption(
    "Windows 11+, macOS 14+, iOS 17+"
)

st.sidebar.caption(
    "Encryption and MFA required for laptops and phones"
)

st.sidebar.caption(
    "Device check-in within 30 days"
)

st.sidebar.caption(
    "Security token usage within 365 days"
)

st.sidebar.caption(
    "Illustrative hardware refresh threshold: 4 years"
)


# Calculate dashboard metrics

active = devices[
    devices["status"] == "In Use"
]

non_compliant = active[
    active["compliance_status"] == "Non-compliant"
]

compliant = active[
    active["compliance_status"] == "Compliant"
]

compliance_rate = (
    len(compliant) / len(active) * 100
    if len(active) > 0
    else None
)


# KPI cards

c1, c2, c3, c4, c5 = st.columns(5)

c1.metric(
    "Total Devices",
    len(devices)
)

c2.metric(
    "Active Devices",
    len(active)
)

c3.metric(
    "Compliance Rate",
    f"{compliance_rate:.1f}%"
    if compliance_rate is not None
    else "N/A"
)

c4.metric(
    "Non-compliant",
    len(non_compliant)
)

c5.metric(
    "Refresh Due",
    int(devices["refresh_due"].sum())
)

st.divider()


# Dashboard navigation

tab1, tab2, tab3, tab4 = st.tabs([
    "💻 Asset Inventory",
    "🛡️ Security Compliance",
    "📋 Remediation Center",
    "📊 IT Service Analytics"
])


# TAB 1: Asset Inventory

with tab1:

    st.header("IT Asset Inventory & Lifecycle")

    if devices.empty:

        st.warning("No devices match the selected filters.")

    else:

        left, right = st.columns(2)

        with left:

            st.subheader("Devices by Type")

            st.bar_chart(
                devices["device_type"].value_counts()
            )

        with right:

            st.subheader("Device Lifecycle Status")

            st.bar_chart(
                devices["status"].value_counts()
            )

        st.subheader("Assets by Department")

        st.bar_chart(
            devices["department"].value_counts()
        )

    st.subheader("Enterprise Device Inventory")

    inventory = devices[[
        "device_id",
        "device_type",
        "owner",
        "department",
        "os_name",
        "os_major",
        "status",
        "purchase_date",
        "last_checkin",
        "refresh_due"
    ]]

    st.dataframe(
        inventory,
        width="stretch",
        hide_index=True
    )

    st.download_button(
        label="Download Asset Inventory",
        data=inventory.to_csv(index=False),
        file_name="asset_inventory.csv",
        mime="text/csv"
    )


# TAB 2: Security Compliance

with tab2:

    st.header("Endpoint Security Compliance")

    st.caption(
        "Compliance is calculated only for devices in use. "
        "Retired and in-stock assets are not assessed."
    )

    s1, s2, s3 = st.columns(3)

    s1.metric(
        "Compliant Devices",
        len(compliant)
    )

    s2.metric(
        "Non-compliant Devices",
        len(non_compliant)
    )

    s3.metric(
        "Not Assessed",
        len(devices) - len(active)
    )

    if not devices.empty:

        st.subheader("Overall Compliance Status")

        st.bar_chart(
            devices["compliance_status"].value_counts()
        )

    if not active.empty:

        st.subheader("Compliance Rate by Department")

        department_compliance = (
            active.assign(
                compliant=active[
                    "compliance_status"
                ].eq("Compliant")
            )
            .groupby("department")["compliant"]
            .mean()
            .mul(100)
            .round(2)
        )

        st.bar_chart(department_compliance)

    st.subheader("Security Issues Breakdown")

    issues = [
        issue
        for issue_list in active["issues"]
        for issue in issue_list
    ]

    if issues:

        issue_counts = pd.Series(
            issues
        ).value_counts()

        st.bar_chart(issue_counts)

    else:

        st.info(
            "No security issues found in the selected "
            "active devices."
        )

    st.subheader("Device Compliance Records")

    st.dataframe(
        devices[[
            "device_id",
            "device_type",
            "department",
            "encrypted",
            "mfa_enrolled",
            "compliance_status",
            "issues_text"
        ]],
        width="stretch",
        hide_index=True
    )


# TAB 3: Remediation Center

with tab3:

    st.header("Cybersecurity Remediation Center")

    st.caption(
        "Recommended actions are generated from "
        "simulated security policy violations."
    )

    remediation = non_compliant[[
        "device_id",
        "device_type",
        "owner",
        "department",
        "issues_text",
        "recommended_action",
        "last_checkin"
    ]].copy()

    if remediation.empty:

        st.info(
            "No devices require remediation "
            "under the selected filters."
        )

    else:

        st.warning(
            f"{len(remediation)} devices require "
            "security remediation."
        )

    st.dataframe(
        remediation,
        width="stretch",
        hide_index=True
    )

    st.download_button(
        label="Download Remediation Report",
        data=remediation.to_csv(index=False),
        file_name="remediation_report.csv",
        mime="text/csv"
    )

    st.divider()

    st.subheader("Hardware Refresh Planning")

    refresh_devices = devices[
        devices["refresh_due"]
    ][[
        "device_id",
        "device_type",
        "owner",
        "department",
        "purchase_date",
        "status"
    ]]

    st.metric(
        "Assets Due for Replacement",
        len(refresh_devices)
    )

    st.dataframe(
        refresh_devices,
        width="stretch",
        hide_index=True
    )

    st.download_button(
        label="Download Hardware Refresh Report",
        data=refresh_devices.to_csv(index=False),
        file_name="hardware_refresh_report.csv",
        mime="text/csv"
    )


# TAB 4: IT Service Analytics

with tab4:

    st.header("IT Service Management Analytics")

    st.caption(
        "Ticket analytics follow department filters only. "
        "Tickets are not linked to individual devices."
    )

    tickets = tickets.copy()

    tickets["opened"] = pd.to_datetime(
        tickets["opened"]
    )

    tickets["resolved"] = pd.to_datetime(
        tickets["resolved"]
    )

    tickets["month"] = (
        tickets["opened"]
        .dt.to_period("M")
        .astype(str)
    )

    tickets["resolution_hours"] = (
        tickets["resolved"] - tickets["opened"]
    ).dt.total_seconds() / 3600

    tickets["ticket_status"] = tickets[
        "resolved"
    ].apply(
        lambda value: (
            "Open" if pd.isna(value) else "Resolved"
        )
    )

    average_resolution = tickets[
        "resolution_hours"
    ].mean()

    resolved_count = int(
        tickets["resolved"].notna().sum()
    )

    resolution_rate = (
        resolved_count / len(tickets) * 100
        if len(tickets)
        else None
    )

    t1, t2, t3, t4 = st.columns(4)

    t1.metric(
        "Total Tickets",
        len(tickets)
    )

    t2.metric(
        "Open Tickets",
        int(tickets["resolved"].isna().sum())
    )

    t3.metric(
        "Resolution Rate",
        f"{resolution_rate:.1f}%"
        if resolution_rate is not None
        else "N/A"
    )

    t4.metric(
        "Avg Resolution Time",
        f"{average_resolution:.1f} hrs"
        if pd.notna(average_resolution)
        else "N/A"
    )

    if not tickets.empty:

        left, right = st.columns(2)

        with left:

            st.subheader("Incidents by Category")

            st.bar_chart(
                tickets["category"].value_counts()
            )

        with right:

            st.subheader("Tickets by Priority")

            st.bar_chart(
                tickets["priority"].value_counts()
            )

        st.subheader("Monthly Incident Trends")

        st.line_chart(
            tickets.groupby("month")[
                "ticket_id"
            ].count()
        )

        st.subheader("Monthly Incidents by Category")

        monthly_categories = tickets.pivot_table(
            index="month",
            columns="category",
            values="ticket_id",
            aggfunc="count",
            fill_value=0
        )

        st.bar_chart(monthly_categories)

        st.subheader("Average Resolution Time by Category")

        resolution_by_category = (
            tickets.groupby("category")[
                "resolution_hours"
            ]
            .mean()
            .dropna()
            .round(2)
        )

        if not resolution_by_category.empty:

            st.bar_chart(resolution_by_category)

    st.subheader("IT Support Ticket Records")

    st.dataframe(
        tickets,
        width="stretch",
        hide_index=True
    )

    st.download_button(
        label="Download IT Ticket Report",
        data=tickets.to_csv(index=False),
        file_name="it_ticket_report.csv",
        mime="text/csv"
    )


# Footer

st.divider()

st.caption(
    "Developed by Eric Rathod | "
    "Python • SQLite • Pandas • Streamlit | "
    "Enterprise IT Portfolio Project"
)
