#!/usr/bin/env python3
"""
manage_outreach.py

Simple CLI tool to track guest post outreach, responses, and backlinks.
Stores data in a CSV file for easy spreadsheet import/export.

Usage:
  python3 manage_outreach.py add "Blog Name" "contact@example.com" "Template A" "Admin Mistakes"
  python3 manage_outreach.py status
  python3 manage_outreach.py follow-up
  python3 manage_outreach.py export
"""

import csv
import sys
from datetime import datetime, timedelta
from pathlib import Path

OUTREACH_FILE = "outreach_tracking.csv"

# Column structure
COLUMNS = [
    "Date Pitched",
    "Blog Name",
    "Contact Email",
    "Contact Method",
    "Pitch Template",
    "Topic",
    "Status",
    "Response Date",
    "Acceptance",
    "Post URL",
    "Traffic Driven",
    "Notes"
]

def init_csv():
    """Create CSV if it doesn't exist."""
    if not Path(OUTREACH_FILE).exists():
        with open(OUTREACH_FILE, 'w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=COLUMNS)
            writer.writeheader()
        print(f"✅ Created {OUTREACH_FILE}")

def add_outreach(blog_name, contact, template, topic, method="email"):
    """Add a new outreach record."""
    init_csv()

    with open(OUTREACH_FILE, 'a', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=COLUMNS)
        writer.writerow({
            "Date Pitched": datetime.now().strftime("%Y-%m-%d"),
            "Blog Name": blog_name,
            "Contact Email": contact,
            "Contact Method": method,
            "Pitch Template": template,
            "Topic": topic,
            "Status": "Waiting",
            "Response Date": "",
            "Acceptance": "",
            "Post URL": "",
            "Traffic Driven": "",
            "Notes": ""
        })
    print(f"✅ Added outreach to {blog_name}")

def update_status(blog_name, status, response_date=None, acceptance=None):
    """Update status of a pitch."""
    init_csv()

    rows = []
    found = False
    with open(OUTREACH_FILE, 'r', newline='') as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row["Blog Name"].lower() == blog_name.lower():
                row["Status"] = status
                if response_date:
                    row["Response Date"] = response_date
                if acceptance is not None:
                    row["Acceptance"] = "Yes" if acceptance else "No"
                found = True
            rows.append(row)

    if found:
        with open(OUTREACH_FILE, 'w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=COLUMNS)
            writer.writeheader()
            writer.writerows(rows)
        print(f"✅ Updated {blog_name}")
    else:
        print(f"❌ {blog_name} not found")

def show_status():
    """Show current outreach status."""
    init_csv()

    waiting = []
    accepted = []
    rejected = []

    with open(OUTREACH_FILE, 'r', newline='') as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row["Status"] == "Waiting":
                waiting.append(row)
            elif row["Acceptance"] == "Yes":
                accepted.append(row)
            elif row["Acceptance"] == "No":
                rejected.append(row)

    print(f"\n{'='*60}")
    print(f"OUTREACH STATUS SUMMARY")
    print(f"{'='*60}\n")

    print(f"📬 Waiting for Response: {len(waiting)}")
    for row in waiting:
        try:
            days = (datetime.now() - datetime.strptime(row["Date Pitched"], "%Y-%m-%d")).days
            print(f"   • {row['Blog Name']} ({days} days ago) - {row['Pitch Template']}")
        except ValueError:
            # Fallback if CSV was manually edited with a bad or empty date
            print(f"   • {row['Blog Name']} (Unknown date) - {row['Pitch Template']}")

    print(f"\n✅ Accepted: {len(accepted)}")
    for row in accepted:
        print(f"   • {row['Blog Name']} - {row['Topic']}")
        if row["Post URL"]:
            print(f"     URL: {row['Post URL']}")

    print(f"\n❌ Rejected: {len(rejected)}")
    for row in rejected:
        print(f"   • {row['Blog Name']} - {row['Notes'] or 'No feedback'}")

    print(f"\n{'='*60}\n")

def show_follow_ups():
    """Show pitches that need follow-up (>14 days, still waiting)."""
    init_csv()

    follow_up_list = []

    with open(OUTREACH_FILE, 'r', newline='') as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row["Status"] == "Waiting":
                try:
                    date_pitched = datetime.strptime(row["Date Pitched"], "%Y-%m-%d")
                    days_ago = (datetime.now() - date_pitched).days
                    if days_ago > 14:
                        follow_up_list.append((row["Blog Name"], row["Contact Email"], days_ago))
                except ValueError:
                    continue # Skip rows with unparsable dates

    if follow_up_list:
        print(f"\n⏰ FOLLOW-UP NEEDED ({len(follow_up_list)} blogs):\n")
        for blog, email, days in follow_up_list:
            print(f"   • {blog} ({days} days) - {email}")
    else:
        print("\n✅ No follow-ups needed right now.\n")

def export_csv():
    """Export full tracking data."""
    if Path(OUTREACH_FILE).exists():
        print(f"✅ Outreach data saved to {OUTREACH_FILE}")
        print(f"   You can open this in Excel or Google Sheets")
    else:
        print("❌ No outreach data yet")

def main():
    init_csv()

    if len(sys.argv) < 2:
        print("Usage:")
        print("  python3 manage_outreach.py add <blog> <email> <template> <topic>")
        print("  python3 manage_outreach.py update <blog> <status> [response-date] [yes/no]")
        print("  python3 manage_outreach.py status")
        print("  python3 manage_outreach.py follow-up")
        print("  python3 manage_outreach.py export")
        return

    cmd = sys.argv[1].lower()

    if cmd == "add":
        if len(sys.argv) < 5:
            print("❌ Usage: add <blog> <email> <template> <topic>")
            return
        blog, email, template, topic = sys.argv[2:6]
        add_outreach(blog, email, template, topic)

    elif cmd == "update":
        if len(sys.argv) < 4:
            print("❌ Usage: update <blog> <status>")
            return
        blog, status = sys.argv[2:4]
        response_date = sys.argv[4] if len(sys.argv) > 4 else datetime.now().strftime("%Y-%m-%d")
        acceptance = sys.argv[5].lower() == "yes" if len(sys.argv) > 5 else None
        update_status(blog, status, response_date, acceptance)

    elif cmd == "status":
        show_status()

    elif cmd == "follow-up":
        show_follow_ups()

    elif cmd == "export":
        export_csv()

    else:
        print(f"❌ Unknown command: {cmd}")

if __name__ == "__main__":
    main()
