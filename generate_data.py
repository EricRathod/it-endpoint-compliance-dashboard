import random
import sqlite3

from datetime import datetime, timedelta
from pathlib import Path

# Database configuration
DB = Path(__file__).resolve().parent / "it_assets.db"

DEPARTMENTS = [
    "IT",
    "Finance",
    "HR",
    "Claims",
    "Underwriting",
    "Legal",
    "Compliance"
]

CATEGORIES = [
    "Hardware",
    "Software",
    "Network",
    "Password/Access",
    "Email/M365",
    "Mobile Device",
    "Security Alert"
]


def main():

    random.seed(42)
    now = datetime.now().replace(microsecond=0)

    with sqlite3.connect(DB) as conn:

        conn.execute("PRAGMA foreign_keys = ON")

        # Create database tables
        conn.executescript("""
            DROP TABLE IF EXISTS tickets;
            DROP TABLE IF EXISTS devices;
            DROP TABLE IF EXISTS users;

            CREATE TABLE users (
                user_id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                department TEXT NOT NULL,
                mfa_enrolled INTEGER NOT NULL
            );

            CREATE TABLE devices (
                device_id TEXT PRIMARY KEY,
                user_id INTEGER REFERENCES users(user_id),
                device_type TEXT NOT NULL,
                os_name TEXT,
                os_major INTEGER,
                encrypted INTEGER,
                status TEXT,
                purchase_date TEXT,
                last_checkin TEXT
            );

            CREATE TABLE tickets (
                ticket_id INTEGER PRIMARY KEY,
                user_id INTEGER REFERENCES users(user_id),
                category TEXT,
                priority TEXT,
                opened TEXT,
                resolved TEXT
            );
        """)

        users = []
        devices = []
        tickets = []

        # Generate synthetic employees
        for uid in range(1, 61):

            users.append((
                uid,
                f"Employee {uid:03d}",
                random.choice(DEPARTMENTS),
                int(random.random() < 0.90)
            ))

        conn.executemany(
            "INSERT INTO users VALUES (?, ?, ?, ?)",
            users
        )

        # Generate IT assets
        device_number = 1

        for uid, *_ in users:

            types = ["Laptop"]

            if random.random() < 0.75:
                types.append("Phone")

            if random.random() < 0.60:
                types.append("YubiKey")

            for dtype in types:

                if dtype == "Laptop":

                    os_name = random.choice(
                        ["Windows", "Windows", "macOS"]
                    )

                    os_major = (
                        random.choice([10, 11, 11, 11])
                        if os_name == "Windows"
                        else random.choice([13, 14, 15])
                    )

                elif dtype == "Phone":

                    os_name = "iOS"
                    os_major = random.choice([16, 17, 18])

                else:

                    os_name = "N/A"
                    os_major = 0

                status = random.choices(
                    ["In Use", "In Stock", "Retired"],
                    weights=[80, 10, 10]
                )[0]

                purchase = now - timedelta(
                    days=random.randint(60, 1825)
                )

                checkin = max(
                    purchase,
                    now - timedelta(
                        days=random.choice(
                            [1, 3, 7, 14, 45, 80, 400]
                            if dtype == "YubiKey"
                            else [1, 3, 7, 14, 45, 80]
                        )
                    )
                )

                devices.append((
                    f"DEV-{device_number:04d}",
                    uid if status == "In Use" else None,
                    dtype,
                    os_name,
                    os_major,
                    int(random.random() < 0.92),
                    status,
                    purchase.date().isoformat(),
                    checkin.date().isoformat()
                ))

                device_number += 1

        conn.executemany(
            "INSERT INTO devices VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            devices
        )

        # Generate IT support tickets
        for tid in range(1, 321):

            opened = now - timedelta(
                hours=random.randint(1, 180 * 24)
            )

            resolved = opened + timedelta(
                hours=random.choice(
                    [1, 2, 4, 8, 24, 48, 72]
                )
            )

            if random.random() < 0.08 or resolved > now:
                resolved = None

            tickets.append((
                tid,
                random.randint(1, 60),
                random.choice(CATEGORIES),
                random.choice(["Low", "Medium", "High"]),
                opened.isoformat(),
                resolved.isoformat() if resolved else None
            ))

        conn.executemany(
            "INSERT INTO tickets VALUES (?, ?, ?, ?, ?, ?)",
            tickets
        )

        conn.commit()

    print("=" * 45)
    print("IT ASSET DATABASE GENERATED SUCCESSFULLY")
    print("=" * 45)
    print(f"Employees: {len(users)}")
    print(f"Devices: {len(devices)}")
    print(f"Tickets: {len(tickets)}")
    print(f"Departments: {len(DEPARTMENTS)}")
    print(f"Database: {DB.name}")
    print("Dataset type: Synthetic")
    print("=" * 45)


if __name__ == "__main__":
    main()
