"""Tests for CLI interface."""

import re

import pytest
from click.testing import CliRunner

from newsletter_uploader.cli import main


@pytest.fixture
def runner():
    """Create a CLI runner."""
    return CliRunner()


@pytest.fixture
def html_file(tmp_path):
    """Create a test HTML file."""
    html_path = tmp_path / "test.html"
    html_path.write_text("<html><body>Test</body></html>")
    return html_path


@pytest.fixture
def at_terminal(monkeypatch):
    """Stand in for a person's terminal, which CliRunner doesn't have."""
    monkeypatch.setattr("newsletter_uploader.cli.at_terminal", lambda: True)
    monkeypatch.setattr("newsletter_uploader.confirm.at_terminal", lambda: True)


@pytest.fixture
def client(mocker):
    """Stand-in Mailchimp client that records what would be written."""
    client = mocker.patch("newsletter_uploader.cli.MailchimpClient").return_value
    client.create_campaign.return_value = {"id": "new123", "web_id": 1}
    client._get_campaign.return_value = {"web_id": 1}
    return client


class TestCLI:
    """Test CLI interface."""

    def test_cli_requires_html_file(self, runner):
        """Test CLI requires HTML file argument."""
        result = runner.invoke(main, [])
        assert result.exit_code != 0
        assert (
            "Missing argument" in result.output or "required" in result.output.lower()
        )

    def test_cli_requires_audience(self, runner, html_file):
        """Test CLI requires --audience option."""
        result = runner.invoke(
            main,
            [
                str(html_file),
                "--subject",
                "Test",
                "--preview",
                "Preview",
                "--api-key",
                "test-key-us5",
            ],
        )
        assert result.exit_code != 0
        assert "audience" in result.output.lower()

    def test_cli_requires_subject(self, runner, html_file):
        """Test CLI requires --subject option."""
        result = runner.invoke(
            main,
            [
                str(html_file),
                "--audience",
                "uk",
                "--preview",
                "Preview",
                "--api-key",
                "test-key-us5",
            ],
        )
        assert result.exit_code != 0
        assert "subject" in result.output.lower()

    def test_cli_requires_preview(self, runner, html_file):
        """Test CLI requires --preview option."""
        result = runner.invoke(
            main,
            [
                str(html_file),
                "--audience",
                "uk",
                "--subject",
                "Test",
                "--api-key",
                "test-key-us5",
            ],
        )
        assert result.exit_code != 0
        assert "preview" in result.output.lower()

    def test_cli_requires_api_key(self, runner, html_file):
        """Test CLI requires API key."""
        result = runner.invoke(
            main,
            [
                str(html_file),
                "--audience",
                "uk",
                "--subject",
                "Test",
                "--preview",
                "Preview",
            ],
        )
        assert result.exit_code == 1
        assert "MAILCHIMP_API_KEY not found" in result.output

    def test_cli_accepts_valid_audiences(self, runner, html_file, mocker, at_terminal):
        """Test CLI accepts valid audience values."""
        # Mock the MailchimpClient and uploader
        mocker.patch("newsletter_uploader.cli.MailchimpClient")
        mock_uploader = mocker.patch(
            "newsletter_uploader.cli.NewsletterUploader"
        ).return_value
        mock_uploader.upload.return_value = {
            "campaign_id": "test123",
            "web_id": 12345,
        }

        for audience in ["uk", "us", "all"]:
            result = runner.invoke(
                main,
                [
                    str(html_file),
                    "--audience",
                    audience,
                    "--subject",
                    "Test",
                    "--preview",
                    "Preview",
                    "--api-key",
                    "test-key-us5",
                ],
                input="yes\n",
            )
            assert result.exit_code == 0

    def test_cli_rejects_invalid_audience(self, runner, html_file):
        """Test CLI rejects invalid audience values."""
        result = runner.invoke(
            main,
            [
                str(html_file),
                "--audience",
                "invalid",
                "--subject",
                "Test",
                "--preview",
                "Preview",
                "--api-key",
                "test-key-us5",
            ],
        )
        assert result.exit_code != 0
        assert "invalid" in result.output.lower() or "choice" in result.output.lower()

    def test_cli_success_output(self, runner, html_file, mocker, at_terminal):
        """Test CLI success output formatting."""
        mocker.patch("newsletter_uploader.cli.MailchimpClient")
        mock_uploader = mocker.patch(
            "newsletter_uploader.cli.NewsletterUploader"
        ).return_value
        mock_uploader.upload.return_value = {
            "campaign_id": "abc123",
            "web_id": 99999,
        }

        result = runner.invoke(
            main,
            [
                str(html_file),
                "--audience",
                "uk",
                "--subject",
                "Test Subject",
                "--preview",
                "Test Preview",
                "--api-key",
                "test-key-us5",
            ],
            input="yes\n",
        )

        assert result.exit_code == 0
        assert "✅ DRAFT CAMPAIGN CREATED SUCCESSFULLY" in result.output
        assert "abc123" in result.output
        assert "99999" in result.output
        assert "Test Subject" in result.output
        assert "Edit in Mailchimp" in result.output

    def test_cli_handles_file_not_found(self, runner, mocker):
        """Test CLI handles file not found error."""
        result = runner.invoke(
            main,
            [
                "nonexistent.html",
                "--audience",
                "uk",
                "--subject",
                "Test",
                "--preview",
                "Preview",
                "--api-key",
                "test-key-us5",
            ],
        )
        # File should not exist, so Click should error before we even try to upload
        assert result.exit_code != 0

    def test_cli_refuses_hosting_links_before_mailchimp(self, runner, tmp_path, mocker):
        """The CLI exits 1 and creates no campaign for a hosting link."""
        html_path = tmp_path / "2026-11-03-us.html"
        html_path.write_text(
            '<html><body><a href="https://x.vercel.app/">Dashboard</a></body></html>'
        )
        client = mocker.patch("newsletter_uploader.cli.MailchimpClient").return_value

        result = runner.invoke(
            main,
            [
                str(html_path),
                "--audience",
                "us",
                "--subject",
                "Test",
                "--preview",
                "Preview",
                "--api-key",
                "test-key-us5",
            ],
        )

        assert result.exit_code == 1
        assert "x.vercel.app" in result.output
        assert "policyengine.org" in result.output
        client.create_campaign.assert_not_called()
        client.upload_content.assert_not_called()

    def test_cli_refuses_a_hosting_link_in_the_subject(self, runner, tmp_path, mocker):
        """A hosting address in --subject stops the CLI before Mailchimp."""
        html_path = tmp_path / "2026-11-03-us.html"
        html_path.write_text("<html><body>Clean</body></html>")
        client = mocker.patch("newsletter_uploader.cli.MailchimpClient").return_value

        result = runner.invoke(
            main,
            [
                str(html_path),
                "--audience",
                "us",
                "--subject",
                "New: ballot-measures-2026.vercel.app",
                "--preview",
                "Preview",
                "--api-key",
                "test-key-us5",
            ],
        )

        assert result.exit_code == 1
        assert "subject line" in result.output
        client.create_campaign.assert_not_called()
        client.upload_content.assert_not_called()


NEW = ["--audience", "uk"]
REPLACE = ["--campaign-id", "draft42"]


class TestAsksFirst:
    """Nothing is written until a person has seen the upload and said yes."""

    def args(self, html_file, target, subject="Made-up subject"):
        """Arguments for one upload."""
        text = ["--subject", subject, "--preview", "Made-up preview"]
        text += ["--list-id", "made-up-list"]
        return [str(html_file), *target, *text, "--api-key", "test-key-us5"]

    def code(self, result):
        """The code printed for the second run."""
        return re.search(r"--confirm ([0-9a-f]{12})", result.output).group(1)

    @pytest.mark.parametrize("target", [NEW, REPLACE])
    @pytest.mark.parametrize("piped", ["", "yes\n"])
    def test_without_a_terminal_it_only_shows(
        self, runner, html_file, client, target, piped
    ):
        """The agent's first run shows everything and writes nothing."""
        result = runner.invoke(main, self.args(html_file, target), input=piped)
        assert result.exit_code == 1
        assert client.mock_calls == []
        args = self.args(html_file, target)
        for shown in (args[0], "Made-up subject", "Made-up preview", "list: made-up"):
            assert shown in result.output
        if target == NEW:
            assert "Create a new" in result.output
            assert "Audience: UK" in result.output
        else:
            assert "Replace the Mailchimp draft campaign draft42" in result.output
            assert "Audience: stays as set in that draft" in result.output
            assert "in their own terminal" in result.output
            assert "--confirm" not in result.output

    def test_the_code_lets_the_same_upload_through(self, runner, html_file, client):
        """After the person's yes, the second run writes what was shown."""
        args = self.args(html_file, NEW)
        code = self.code(runner.invoke(main, args))
        result = runner.invoke(main, [*args, "--confirm", code])
        assert result.exit_code == 0
        client.create_campaign.assert_called_once()
        client.upload_content.assert_called_once()

    @pytest.mark.parametrize("terminal", [False, True])
    def test_a_code_never_replaces_a_draft(
        self, runner, html_file, client, mocker, terminal
    ):
        """Not even the right code, and not at a terminal either."""
        mocker.patch("newsletter_uploader.cli.at_terminal", lambda: terminal)
        mocker.patch("newsletter_uploader.cli.confirmation_code", lambda *a, **k: "x")
        args = [*self.args(html_file, REPLACE), "--confirm", "x"]
        result = runner.invoke(main, args, input="yes\n")
        assert result.exit_code == 1
        assert "--confirm works only for a new draft" in result.output
        assert client.mock_calls == []

    def test_a_typed_yes_replaces_a_draft(self, runner, html_file, client, at_terminal):
        """A person at a terminal is told what is lost, and can go on."""
        args = self.args(html_file, REPLACE)
        result = runner.invoke(main, args, input="yes\n")
        assert result.exit_code == 0
        assert "will be lost" in result.output
        client.update_campaign.assert_called_once()
        client.upload_content.assert_called_once()
        client.create_campaign.assert_not_called()

    @pytest.mark.parametrize("target", [NEW, REPLACE])
    def test_a_file_changed_during_the_question_is_not_uploaded(
        self, runner, html_file, client, at_terminal, mocker, target
    ):
        """What was read and shown is what goes up."""
        shown = html_file.read_text()

        def change_the_file_then_agree(question):
            html_file.write_text("<html><body>Never shown</body></html>")
            return True

        mocker.patch(
            "newsletter_uploader.cli.person_says_yes", change_the_file_then_agree
        )
        result = runner.invoke(main, self.args(html_file, target))
        assert result.exit_code == 0
        assert client.upload_content.call_args[0][1] == shown

    def test_a_file_changed_after_the_code_check_is_not_uploaded(
        self, runner, html_file, client, mocker
    ):
        """The run with a code also uploads the content the code was checked on."""
        shown = html_file.read_text()
        args = self.args(html_file, NEW)
        code = self.code(runner.invoke(main, args))

        def change_the_file(**kwargs):
            html_file.write_text("<html><body>Never shown</body></html>")
            return client

        mocker.patch("newsletter_uploader.cli.MailchimpClient", change_the_file)
        result = runner.invoke(main, [*args, "--confirm", code])
        assert result.exit_code == 0
        assert client.upload_content.call_args[0][1] == shown

    @pytest.mark.parametrize("change", ["file", "subject", "list", "made up"])
    def test_the_code_covers_only_what_was_shown(
        self, runner, html_file, client, change
    ):
        """A changed file, subject or list needs a new yes."""
        code = self.code(runner.invoke(main, self.args(html_file, NEW)))
        args = self.args(html_file, NEW)
        if change == "file":
            html_file.write_text("<html><body>Changed</body></html>")
        elif change == "subject":
            args = self.args(html_file, NEW, subject="Another subject")
        elif change == "list":
            args = [*args, "--list-id", "another-list"]
        else:
            code = "yes"
        result = runner.invoke(main, [*args, "--confirm", code])
        assert result.exit_code == 1
        assert "doesn't match" in result.output
        assert client.mock_calls == []

    @pytest.mark.parametrize("target", [NEW, REPLACE])
    @pytest.mark.parametrize("answer", ["no\n", "\n", ""])
    def test_anything_but_yes_at_a_terminal_writes_nothing(
        self, runner, html_file, client, at_terminal, target, answer
    ):
        """A no, an empty answer or end of input stops the upload."""
        result = runner.invoke(main, self.args(html_file, target), input=answer)
        assert result.exit_code == 1
        assert client.mock_calls == []
