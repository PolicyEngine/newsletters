"""Tests for the scripts that change subscribers, against a stand-in Mailchimp.

Every address is made up and nothing here reaches the network.
"""

import hashlib
import importlib.util
import os
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
COUNTRY_SCRIPTS = ["sync_country_from_location", "assign_countries"]
ALL_SCRIPTS = [*COUNTRY_SCRIPTS, "add_uk_contacts"]


class Response:
    """The parts of a requests response that the scripts use."""

    def __init__(self, status_code, data=None):
        self.status_code = status_code
        self.data = data or {}

    def json(self):
        return self.data


class FakeMailchimp:
    """Takes the place of ``requests`` and records every call."""

    def __init__(self, members=()):
        self.members = {member["id"]: member for member in members}
        self.lookup_status = {}
        self.list_status = 200
        self.write_status = 200
        self.writes = []

    def get(self, url, auth=None):
        if "/members?" in url:
            return Response(self.list_status, {"members": list(self.members.values())})
        member_id = url.rsplit("/", 1)[1]
        if member_id in self.lookup_status:
            return Response(self.lookup_status[member_id])
        if member_id in self.members:
            return Response(200, self.members[member_id])
        return Response(404)

    def post(self, url, auth=None, json=None):
        self.writes.append(("POST", url, json))
        if member_id(json["email_address"]) in self.members:
            return Response(400, {"title": "Member Exists"})
        return Response(self.write_status)

    def patch(self, url, auth=None, json=None):
        self.writes.append(("PATCH", url, json))
        return Response(self.write_status)


def member_id(email):
    return hashlib.md5(email.lower().encode()).hexdigest()


def member(email, status="subscribed", country="", code="GB"):
    return {
        "id": member_id(email),
        "email_address": email,
        "status": status,
        "merge_fields": {"COUNTRY": country, "FNAME": "Madeup"},
        "location": {"country_code": code},
        "tags": [{"name": "US"}],
    }


@pytest.fixture
def run(monkeypatch, capsys):
    """Run a script's main() with a stand-in Mailchimp, terminal and person."""

    def run_script(
        name,
        mailchimp,
        *args,
        answer=None,
        terminal=True,
        contacts=None,
        tmp_path=None,
    ):
        script = load(name)
        monkeypatch.setattr(script, "requests", mailchimp)
        if name == "assign_countries":
            mappings = {
                "tags": {"us": []},
                "uk_organizations": ["example.com"],
                "us_organizations": [],
            }
            monkeypatch.setattr(script, "load_mappings", lambda: mappings)
        if contacts is not None:
            path = tmp_path / "uk_contacts.csv"
            rows = "".join(f"{email},Madeup\n" for email in contacts)
            path.write_text("email,first_name\n" + rows)
            monkeypatch.setattr(script, "__file__", str(tmp_path / "script.py"))
            monkeypatch.setattr(script, "CSV_PATH", path, raising=False)

        def typed(prompt=""):
            print(prompt)
            if answer is None:
                raise EOFError
            return answer

        monkeypatch.setenv("MAILCHIMP_API_KEY", "made-up-us0")
        monkeypatch.setattr(sys, "argv", [f"{name}.py", *args])
        monkeypatch.setattr("builtins.input", typed)
        monkeypatch.setattr(sys.stdin, "isatty", lambda: terminal, raising=False)
        monkeypatch.setattr(sys.stdout, "isatty", lambda: terminal, raising=False)
        try:
            code = script.main()
        except SystemExit as stop:
            code = stop.code
        output = capsys.readouterr()
        return code, output.out + output.err

    return run_script


def assert_counts_only(output):
    """No address and no name, in any mode."""
    assert "@" not in output and "Madeup" not in output


def load(name):
    """Import a script without running it."""
    spec = importlib.util.spec_from_file_location(name, SCRIPTS / f"{name}.py")
    script = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(script)
    return script


def without_country():
    return FakeMailchimp(
        [
            member("a@example.com"),
            member("b@example.com"),
            member("c@example.com", country="France"),
            member("d@example.com", status="unsubscribed"),
        ]
    )


@pytest.mark.parametrize("name", COUNTRY_SCRIPTS)
def test_country_scripts_write_after_a_typed_yes(run, name):
    mailchimp = without_country()
    code, output = run(name, mailchimp, answer="yes")
    assert code == 0
    assert_counts_only(output)
    assert [(verb, body) for verb, _, body in mailchimp.writes] == [
        ("PATCH", {"merge_fields": {"COUNTRY": "United Kingdom"}})
    ] * 2


@pytest.mark.parametrize("name", COUNTRY_SCRIPTS)
@pytest.mark.parametrize("answer", ["no", "", None])
def test_country_scripts_write_nothing_without_a_yes(run, name, answer):
    mailchimp = without_country()
    code, output = run(name, mailchimp, answer=answer)
    assert code != 0
    assert mailchimp.writes == []
    assert_counts_only(output)


@pytest.mark.parametrize("name", COUNTRY_SCRIPTS)
def test_failed_country_writes_are_counted_by_status_code(run, name):
    mailchimp = without_country()
    mailchimp.write_status = 500
    _, output = run(name, mailchimp, answer="yes")
    assert "Failed: 2" in output
    assert "HTTP 500: 2" in output
    assert_counts_only(output)


@pytest.mark.parametrize("name", COUNTRY_SCRIPTS)
def test_country_dry_run_shows_counts_only(run, name):
    mailchimp = without_country()
    code, output = run(name, mailchimp, "--dry-run", terminal=False)
    assert code == 0
    assert mailchimp.writes == []
    assert "2 subscribers" in output
    assert_counts_only(output)


@pytest.mark.parametrize("name", COUNTRY_SCRIPTS)
def test_country_scripts_stop_when_the_list_cannot_be_read(run, name):
    """A failed read isn't shown as a count of nothing to do."""
    mailchimp = without_country()
    mailchimp.list_status = 500
    code, output = run(name, mailchimp, "--dry-run")
    assert code != 0
    assert "HTTP 500" in output


def test_assign_countries_finds_its_mappings():
    assert "uk_organizations" in load("assign_countries").load_mappings()


@pytest.mark.parametrize(
    "domain, ending, matches",
    [
        ("example.ac.uk", "uk", True),
        ("EXAMPLE.CO.UK", "uk", True),
        ("g.uky.edu", "uk", False),
        ("example.uk.com", "uk", False),
        ("exampleuk", "uk", False),
        ("mail.example.com", "example.com", True),
        ("example.com", "example.com", True),
        ("another-example.com", "example.com", False),
        ("example.com.net", "example.com", False),
    ],
)
def test_domains_match_by_whole_labels_at_the_end(domain, ending, matches):
    assert load("assign_countries").domain_ends_with(domain, ending) == matches


@pytest.mark.parametrize(
    "email, tags",
    [
        ("a@g.uky.example.com", []),
        ("b@mail.uk.example.com", []),
        ("c@example.com", []),
        ("d@example.com", ["Not a Made-up grantee"]),
    ],
)
def test_part_of_a_domain_or_tag_sets_no_country(email, tags):
    """ "ample.com" isn't example.com, and part of a tag isn't the tag."""
    mappings = {
        "tags": {"us": ["Made-up grantee"]},
        "uk_organizations": ["ample.com"],
        "us_organizations": ["le.com"],
    }
    country, _ = load("assign_countries").infer_country(email, tags, mappings)
    assert country is None


def test_whole_domains_and_tags_set_the_country():
    infer = load("assign_countries").infer_country
    uk = {"tags": {"us": ["T"]}, "uk_organizations": ["example.com"]}
    us = {"tags": {"us": []}, "uk_organizations": [], "us_organizations": []}
    us["us_organizations"].append("example.com")
    assert infer("a@mail.example.com", [], uk)[0] == "United Kingdom"
    assert infer("a@example.com", ["t"], uk)[0] == "United States of America"
    assert infer("a@example.com", [], us)[0] == "United States of America"


@pytest.mark.parametrize("name", ALL_SCRIPTS)
@pytest.mark.parametrize(
    "args", [["--yes"], ["--yes=1"], ["-y"], ["--dry-run", "--yes"]]
)
def test_yes_option_is_refused(run, tmp_path, name, args):
    mailchimp = without_country()
    contacts = ["new@example.com"]
    code, output = run(
        name, mailchimp, *args, answer="yes", contacts=contacts, tmp_path=tmp_path
    )
    assert code != 0
    assert "--yes no longer exists" in output
    assert mailchimp.writes == []


@pytest.mark.parametrize("name", ALL_SCRIPTS)
def test_no_terminal_writes_nothing_and_shows_no_address(run, tmp_path, name):
    mailchimp = without_country()
    contacts = ["new@example.com"]
    code, output = run(
        name,
        mailchimp,
        answer="yes",
        terminal=False,
        contacts=contacts,
        tmp_path=tmp_path,
    )
    assert code != 0
    assert mailchimp.writes == []
    assert_counts_only(output)


@pytest.mark.parametrize("name", ALL_SCRIPTS)
@pytest.mark.parametrize("args", [[], ["--yes"]])
def test_echo_yes_does_not_get_past_the_question(tmp_path, name, args):
    """The real command, with ``requests`` replaced by a file that records calls."""
    calls = tmp_path / "calls"
    (tmp_path / "requests.py").write_text(
        "def call(*args, **kwargs):\n"
        f"    open({str(calls)!r}, 'a').write('called')\n"
        "    raise SystemExit(3)\n"
        "get = post = put = patch = delete = call\n"
    )
    env = {
        **os.environ,
        "PYTHONPATH": str(tmp_path),
        "MAILCHIMP_API_KEY": "made-up-us0",
    }
    result = subprocess.run(
        [sys.executable, str(SCRIPTS / f"{name}.py"), *args],
        input="yes\n",
        env=env,
        capture_output=True,
        text=True,
        timeout=60,
    )
    assert result.returncode in (1, 2)
    assert "othing was changed" in result.stdout + result.stderr
    assert not calls.exists()


def test_new_uk_contacts_are_added_after_a_yes(run, tmp_path):
    mailchimp = FakeMailchimp([member("old@example.com", country="France")])
    contacts = ["new@example.com", "NEW@example.com", "old@example.com"]
    code, output = run(
        "add_uk_contacts", mailchimp, answer="yes", contacts=contacts, tmp_path=tmp_path
    )
    assert code == 0
    assert "agreed to get the newsletter" in output
    assert "scripts/uk_contacts.csv" in output
    assert str(tmp_path) not in output
    assert_counts_only(output)
    writes = {verb: body for verb, _, body in mailchimp.writes}
    assert len(mailchimp.writes) == 2
    assert writes["PATCH"] == {"merge_fields": {"COUNTRY": "United Kingdom"}}
    assert writes["POST"]["email_address"] == "new@example.com"
    assert writes["POST"]["status"] == "subscribed"


@pytest.mark.parametrize("answer", ["no", "", None])
def test_uk_contacts_write_nothing_without_a_yes(run, tmp_path, answer):
    mailchimp = FakeMailchimp([member("old@example.com")])
    contacts = ["new@example.com", "old@example.com"]
    code, _ = run(
        "add_uk_contacts",
        mailchimp,
        answer=answer,
        contacts=contacts,
        tmp_path=tmp_path,
    )
    assert code != 0
    assert mailchimp.writes == []


def test_uk_contacts_dry_run_shows_counts_only(run, tmp_path):
    mailchimp = FakeMailchimp([member("old@example.com")])
    contacts = ["new@example.com", "old@example.com"]
    code, output = run(
        "add_uk_contacts",
        mailchimp,
        "--dry-run",
        terminal=False,
        contacts=contacts,
        tmp_path=tmp_path,
    )
    assert code == 0
    assert mailchimp.writes == []
    assert "would be added as subscribed: 1" in output
    assert_counts_only(output)


def test_failed_uk_contact_writes_are_counted_by_status_code(run, tmp_path):
    mailchimp = FakeMailchimp([member("old@example.com")])
    mailchimp.write_status = 500
    contacts = ["new@example.com", "old@example.com"]
    code, output = run(
        "add_uk_contacts", mailchimp, answer="yes", contacts=contacts, tmp_path=tmp_path
    )
    assert code != 0
    assert "HTTP 500: 2" in output
    assert_counts_only(output)


@pytest.mark.parametrize("status", ["unsubscribed", "cleaned", "pending", "archived"])
def test_people_who_are_not_subscribed_are_left_alone(run, tmp_path, status):
    mailchimp = FakeMailchimp([member("left@example.com", status=status)])
    contacts = ["left@example.com", "new@example.com"]
    code, output = run(
        "add_uk_contacts", mailchimp, answer="yes", contacts=contacts, tmp_path=tmp_path
    )
    assert code == 0
    assert "or similar, no change: 1" in output
    assert [body["email_address"] for _, _, body in mailchimp.writes] == [
        "new@example.com"
    ]


def test_member_exists_never_resubscribes_anyone(run, tmp_path):
    """The lookup misses an unsubscribed person; adding them says Member Exists."""
    mailchimp = FakeMailchimp([member("left@example.com", status="unsubscribed")])
    mailchimp.lookup_status[member_id("left@example.com")] = 404
    code, output = run(
        "add_uk_contacts",
        mailchimp,
        answer="yes",
        contacts=["left@example.com"],
        tmp_path=tmp_path,
    )
    assert code == 0
    assert "left alone: 1" in output
    # The refused attempt to add them is the only request: nothing sets a
    # status on the person who is already there
    assert [verb for verb, _, _ in mailchimp.writes] == ["POST"]


@pytest.mark.parametrize("status_code", [401, 429, 500])
def test_a_failed_lookup_is_not_a_new_person(run, tmp_path, status_code):
    """Any answer but "not found" means unknown, so no request sets a status."""
    mailchimp = FakeMailchimp([member("left@example.com", status="unsubscribed")])
    mailchimp.lookup_status[member_id("left@example.com")] = status_code
    code, output = run(
        "add_uk_contacts",
        mailchimp,
        answer="yes",
        contacts=["left@example.com"],
        tmp_path=tmp_path,
    )
    assert code != 0
    assert "Lookup failed, no change: 1" in output
    assert f"HTTP {status_code}: 1" in output
    assert_counts_only(output)
    assert mailchimp.writes == []
