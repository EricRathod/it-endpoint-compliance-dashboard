# IT Asset & Endpoint Compliance Dashboard

## Live Demo

[Launch IT Asset & Endpoint Compliance Dashboard](https://eric-it-endpoint-compliance.streamlit.app/)

![Python](https://img.shields.io/badge/Python-3.14-blue)
![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-red)
![SQLite](https://img.shields.io/badge/Database-SQLite-blue)
![Tests](https://img.shields.io/badge/Tests-17%20Passed-brightgreen)
![License](https://img.shields.io/badge/License-MIT-green)

## Project Overview

An interactive enterprise IT asset management and endpoint
compliance dashboard designed to support IT operations,
cybersecurity monitoring, hardware lifecycle management,
and IT service analytics.

The application simulates an enterprise IT environment
using synthetic employee, device, and support ticket data.

It implements configurable, rule-based security policies
inspired by enterprise endpoint management workflows.

## Business Objectives

- Centralize IT asset inventory and ownership information.
- Identify devices that violate endpoint security policies.
- Monitor operating system, encryption, and MFA compliance.
- Identify inactive security tokens.
- Support hardware replacement planning.
- Analyze IT support tickets and resolution performance.
- Generate actionable security remediation reports.

## Key Results

| Metric | Result |
|---|---:|
| Synthetic employees | 60 |
| IT assets | 145 |
| Departments | 7 |
| IT support tickets | 320 |
| Active devices | 110 |
| Compliant devices | 62 |
| Non-compliant devices | 48 |
| Endpoint compliance rate | 56.4% |
| Assets due for replacement | 36 |
| Automated tests passed | 17/17 |

Results represent the initial synthetic dataset.
Date-based metrics may change over time.

## Dashboard Features

### 1. IT Asset Inventory

- Centralized laptop, mobile device, and security token inventory.
- Device ownership and department tracking.
- Asset lifecycle monitoring.
- Hardware replacement identification.
- Interactive filtering and CSV export.

### 2. Endpoint Security Compliance

- Operating system version validation.
- Device encryption monitoring.
- Multi-factor authentication validation.
- Stale device check-in detection.
- YubiKey inactivity monitoring.
- Department-level compliance reporting.

### 3. Cybersecurity Remediation Center

- Identification of non-compliant devices.
- Rule-based remediation recommendations.
- Hardware refresh planning.
- Downloadable remediation and replacement reports.

### 4. IT Service Analytics

- Support ticket volume and priority analysis.
- Open and resolved ticket monitoring.
- Monthly incident trends.
- Average ticket resolution time.
- Resolution rate and category-level reporting.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Application and business logic |
| SQLite | Relational database management |
| SQL | Data retrieval and table relationships |
| Pandas | Data processing and analytics |
| Streamlit | Interactive dashboard development |
| Pytest | Automated software testing |
| Git | Version control |
| GitHub Codespaces | Cloud development environment |

## System Architecture

```mermaid
flowchart TD
    A[Synthetic Data Generator] --> B[SQLite Database]
    B --> C[SQL Data Retrieval]
    C --> D[Pandas Data Processing]
    D --> E[Compliance Engine]
    E --> F[Streamlit Dashboard]
    D --> F
    F --> G[Asset Inventory]
    F --> H[Security Compliance]
    F --> I[Remediation Center]
    F --> J[IT Service Analytics]
    G --> K[CSV Reports]
    I --> K
    J --> K
```

## Simulated Security Policies

| Security Control | Policy |
|---|---|
| Windows | Version 11 or higher |
| macOS | Version 14 or higher |
| iOS | Version 17 or higher |
| Encryption | Required for laptops and phones |
| MFA | Required for laptop and phone users |
| Device check-in | Within 30 days |
| YubiKey usage | Within 365 days |
| Hardware refresh | After approximately 4 years |
| Retired and in-stock devices | Excluded from compliance assessment |

These policies are illustrative and are not official
Microsoft Intune security requirements.

## Project Structure

```text
it-endpoint-compliance-dashboard/
├── app.py
├── compliance.py
├── generate_data.py
├── requirements.txt
├── tests/
│   └── test_compliance.py
├── .gitignore
├── LICENSE
└── README.md
```

## Installation and Setup

Clone the repository:

```bash
git clone https://github.com/EricRathod/it-endpoint-compliance-dashboard.git
cd it-endpoint-compliance-dashboard
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate on Linux or macOS:

```bash
source .venv/bin/activate
```

Activate on Windows:

```powershell
.venv\Scripts\activate
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

Generate the synthetic database:

```bash
python generate_data.py
```

Launch the dashboard:

```bash
streamlit run app.py
```

## Automated Testing

Run the test suite:

```bash
python -m pytest tests/ -v
```

Test results:

- Total test cases: 17
- Passed: 17
- Failed: 0
- Test pass rate: 100%

The test suite validates operating system compliance,
encryption, MFA, device inactivity, asset lifecycle
management, hardware refresh, and remediation logic.

## Future Enhancements

- Microsoft Graph API integration.
- Microsoft Intune device inventory integration.
- Role-based access control.
- Automated security notifications.
- Power BI reporting integration.
- IT service management platform integration.
- Historical compliance trend monitoring.
- CI/CD automation using GitHub Actions.

## Disclaimer

This is an independent educational portfolio project.
All employee, device, and support ticket records are
synthetically generated.

The application does not access real enterprise systems,
Microsoft Intune, or confidential company information.

## Author

**Eric Rathod**

Master of Artificial Intelligence - Design & Development  
Seneca Polytechnic, Canada

- GitHub: https://github.com/EricRathod
- LinkedIn: https://www.linkedin.com/in/eric-rathod-aa335a310/

## License

This project is licensed under the MIT License.
