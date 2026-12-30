"""Tests for the 150-character Mailchimp preview text and HTML preheader guard."""

from unittest.mock import MagicMock

import pytest
import responses

from newsletter_uploader.audience import AudienceType
from newsletter_uploader.mailchimp_client import MailchimpClient
from newsletter_uploader.preview_text import (
    MAX_PREVIEW_TEXT_LENGTH,
    PreviewTextLengthError,
    check_html_preheader_length,
    check_preview_text_length,
    extract_preheader,
    main,
)
from newsletter_uploader.uploader import NewsletterUploader


class TestPreviewTextChecks:
    def test_allows_exactly_150_characters(self):
        check_preview_text_length("a" * MAX_PREVIEW_TEXT_LENGTH)

    def test_rejects_151_characters(self):
        with pytest.raises(PreviewTextLengthError, match="151 characters"):
            check_preview_text_length("a" * (MAX_PREVIEW_TEXT_LENGTH + 1))

    def test_extracts_and_decodes_hidden_preheader(self):
        doc = (
            "<html><body>\n"
            '<div style="display: none; max-height: 0;">\n'
            "    Ofgem&rsquo;s January   price cap.\n"
            "</div>\n"
            "</body></html>"
        )
        assert extract_preheader(doc) == (2, "Ofgem\u2019s January price cap.")

    def test_html_preheader_rejects_over_limit(self):
        long_text = "x" * (MAX_PREVIEW_TEXT_LENGTH + 1)
        doc = f'<html><body><div style="display:none">{long_text}</div></body></html>'
        with pytest.raises(PreviewTextLengthError, match="line 1"):
            check_html_preheader_length(doc)

    def test_cli_exits_1_when_preheader_exceeds_limit(self, tmp_path, capsys):
        html_path = tmp_path / "too-long.html"
        long_preheader = "y" * 160
        html_path.write_text(
            f'<html><body>\n<div style="display: none;">{long_preheader}</div>\n'
            "</body></html>",
            encoding="utf-8",
        )
        assert main(["preview_text", str(html_path)]) == 1
        assert capsys.readouterr().out.strip() == "2:160"

    def test_cli_exits_0_when_within_limit(self, tmp_path):
        html_path = tmp_path / "ok.html"
        html_path.write_text(
            f'<html><body><div style="display: none;">{"y" * 150}</div></body></html>',
            encoding="utf-8",
        )
        assert main(["preview_text", str(html_path)]) == 0


class TestMailchimpAndUploaderPreviewGuard:
    @responses.activate
    def test_create_campaign_rejects_long_preview_before_http(self):
        client = MailchimpClient(api_key="test-key-us5", list_id="list123")
        with pytest.raises(PreviewTextLengthError, match="151 characters"):
            client.create_campaign(
                subject="Test",
                preview_text="a" * 151,
                title="2026-12-07-uk",
            )
        assert len(responses.calls) == 0

    @responses.activate
    def test_update_campaign_rejects_long_preview_before_http(self):
        client = MailchimpClient(api_key="test-key-us5", list_id="list123")
        with pytest.raises(PreviewTextLengthError, match="151 characters"):
            client.update_campaign("camp123", preview_text="a" * 151)
        assert len(responses.calls) == 0

    @pytest.mark.parametrize("method", ["upload", "update"])
    def test_uploader_rejects_long_html_preheader_before_mailchimp(
        self, tmp_path, method
    ):
        mock_client = MagicMock(spec=MailchimpClient)
        html_path = tmp_path / "2026-12-07-uk.html"
        html_path.write_text(
            f'<html><body><div style="display: none;">{"z" * 155}</div></body></html>',
            encoding="utf-8",
        )
        uploader = NewsletterUploader(mock_client)
        with pytest.raises(PreviewTextLengthError, match="155 characters"):
            if method == "upload":
                uploader.upload(
                    html_file=html_path,
                    audience=AudienceType.UK,
                    subject="Test",
                    preview_text="Short preview",
                )
            else:
                uploader.update(
                    campaign_id="camp123",
                    html_file=html_path,
                    preview_text="Short preview",
                )
        assert mock_client.mock_calls == []
