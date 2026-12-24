#!/usr/bin/env python3
"""
Add UK contacts from scripts/uk_contacts.csv, after a person's yes.

- New people are added as subscribed, with COUNTRY "United Kingdom".
- People already subscribed only have COUNTRY set to "United Kingdom".
- Everyone else already on the list (unsubscribed, cleaned, pending and so
  on) is left exactly as they are. This script never changes the status of
  someone who is on the list.

It shows counts, then asks at a terminal. --dry-run shows the counts only.
"""

import csv
import hashlib
import os
import sys
import requests
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from newsletter_uploader.confirm import (  # noqa: E402
    NO_TERMINAL,
    at_terminal,
    parse_dry_run,
    person_says_yes,
)

LIST_ID = "71ed1f89d8"
CSV_PATH = Path(__file__).parent / "uk_contacts.csv"
UK = "United Kingdom"


def get_subscriber_id(email):
    """Get Mailchimp subscriber ID (MD5 hash of lowercase email)."""
    return hashlib.md5(email.lower().encode()).hexdigest()


def read_contacts(csv_path):
    """Read the CSV, keeping one row per address."""
    contacts = {}
    with open(csv_path) as f:
        for row in csv.DictReader(f):
            email = (row['email'] or '').strip()
            if email:  # Skip empty rows
                contacts.setdefault(get_subscriber_id(email), {
                    'id': get_subscriber_id(email),
                    'email': email,
                    'first_name': (row['first_name'] or '').strip(),
                })
    return list(contacts.values())


def is_member_exists(response):
    """Whether Mailchimp refused to add someone who is already on the list."""
    try:
        return response.json().get('title') == 'Member Exists'
    except ValueError:
        return False


def print_status_codes(failed):
    """Print how many requests failed with each status code."""
    for status, count in failed.items():
        print(f"    HTTP {status}: {count}")


def main():
    dry_run = parse_dry_run("Add UK contacts from scripts/uk_contacts.csv.")

    if not dry_run and not at_terminal():
        print(NO_TERMINAL)
        return 1

    API_KEY = os.getenv("MAILCHIMP_API_KEY")
    if not API_KEY:
        print("Error: MAILCHIMP_API_KEY not set")
        return 1

    MEMBERS_URL = f"https://{API_KEY.split('-')[-1]}.api.mailchimp.com/3.0/lists/{LIST_ID}/members"
    auth = ("anystring", API_KEY)

    contacts = read_contacts(CSV_PATH)

    # Look everyone up first. Nothing is written in this loop.
    new, set_country = [], []
    already_set = left_alone = 0
    failed = Counter()

    for contact in contacts:
        response = requests.get(f"{MEMBERS_URL}/{contact['id']}", auth=auth)
        if response.status_code == 404:
            new.append(contact)
        elif response.status_code != 200:
            failed[response.status_code] += 1  # Unknown, so not treated as new
        else:
            member = response.json()
            if member.get('status') != 'subscribed':
                left_alone += 1
            elif member.get('merge_fields', {}).get('COUNTRY', '').strip() == UK:
                already_set += 1
            else:
                set_country.append(contact)

    print(f"List of people: scripts/{CSV_PATH.name}")
    print(f"  People in the file: {len(contacts)}")
    print(f"  New, would be added as subscribed: {len(new)}")
    print(f"  Already subscribed, country would be set to {UK}: {len(set_country)}")
    print(f"  Already subscribed with that country, no change: {already_set}")
    print(f"  Unsubscribed, cleaned, pending or similar, no change: {left_alone}")
    print(f"  Lookup failed, no change: {failed.total()}")
    print_status_codes(failed)
    print("\nEveryone added must have agreed to get the newsletter.")

    if dry_run:
        print("\nDry run: nothing was changed.")
        return 1 if failed else 0

    if not new and not set_country:
        print("\nNothing to change.")
        return 1 if failed else 0

    if not person_says_yes(
        f"\nAdd {len(new)} people who have agreed to get the newsletter, and set "
        f"the country of {len(set_country)} subscribers?"
    ):
        return 1

    added = updated = 0

    for contact in set_country:
        response = requests.patch(
            f"{MEMBERS_URL}/{contact['id']}",
            auth=auth,
            json={"merge_fields": {"COUNTRY": UK}},
        )
        if response.status_code == 200:
            updated += 1
        else:
            failed[response.status_code] += 1

    for contact in new:
        # POST only creates: Mailchimp refuses it for someone on the list
        response = requests.post(
            MEMBERS_URL,
            auth=auth,
            json={
                "email_address": contact['email'],
                "status": "subscribed",
                "merge_fields": {
                    "FNAME": contact['first_name'],
                    "COUNTRY": UK,
                },
            },
        )
        if response.status_code == 200:
            added += 1
        elif is_member_exists(response):
            left_alone += 1  # On the list after all: change nothing
        else:
            failed[response.status_code] += 1

    print("\nDone.")
    print(f"  Added: {added}")
    print(f"  Country set: {updated}")
    print(f"  Already on the list and left alone: {already_set + left_alone}")
    print(f"  Failed, lookups included: {failed.total()}")
    print_status_codes(failed)

    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
