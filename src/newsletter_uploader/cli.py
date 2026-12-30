"""Command-line interface for newsletter uploader."""

import hashlib
import json
import sys
from pathlib import Path

import click

from .audience import AudienceType
from .confirm import at_terminal, person_says_yes
from .mailchimp_client import MailchimpClient
from .uploader import NewsletterUploader, read_checked_html


def confirmation_code(html_content: str, **shown) -> str:
    """Code for exactly this upload: any change to it gives another code."""
    text = json.dumps([html_content, shown], sort_keys=True)
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:12]


@click.command()
@click.argument("html_file", type=click.Path(exists=True, path_type=Path))
@click.option(
    "--audience",
    type=click.Choice(["uk", "us", "all"], case_sensitive=False),
    help="Target audience: uk, us, or all. Required for new campaigns.",
)
@click.option("--subject", required=True, help="Email subject line")
@click.option("--preview", required=True, help="Preview text (shown in email inbox)")
@click.option(
    "--title",
    help="Internal campaign title (defaults to filename)",
)
@click.option(
    "--api-key",
    envvar="MAILCHIMP_API_KEY",
    help="Mailchimp API key (or set MAILCHIMP_API_KEY env var)",
)
@click.option(
    "--list-id",
    envvar="MAILCHIMP_LIST_ID",
    default="71ed1f89d8",
    help="Mailchimp list ID (or set MAILCHIMP_LIST_ID env var)",
)
@click.option(
    "--campaign-id",
    help="Update existing campaign instead of creating new one",
)
@click.option(
    "--confirm",
    "confirm_code",
    metavar="CODE",
    help="Code from an earlier run of the same command, once a person has said "
    "yes. New drafts only",
)
def main(
    html_file,
    audience,
    subject,
    preview,
    title,
    api_key,
    list_id,
    campaign_id,
    confirm_code,
):
    """
    Upload newsletter HTML to Mailchimp as a draft campaign.

    Shows what it would write, then asks. Without a terminal it writes nothing.
    For a new draft it then prints a code: show the summary to a person and,
    after their yes, run the same command again with --confirm CODE. Replacing
    a draft takes a yes typed at a terminal.

    \b
    Examples:
      # UK subscribers only
      upload-newsletter editions/2025-10-01-uk.html \\
        --audience uk \\
        --subject "UK Happy Hour Tomorrow" \\
        --preview "Join us for drinks"

      # All non-UK subscribers
      upload-newsletter editions/2025-01-15-us.html \\
        --audience us \\
        --subject "New US Research" \\
        --preview "Latest policy analysis"

      # All subscribers
      upload-newsletter editions/2025-01-01-global.html \\
        --audience all \\
        --subject "Year in Review" \\
        --preview "Our 2024 impact"
    """
    # Validate API key
    if not api_key:
        click.echo(
            "Error: MAILCHIMP_API_KEY not found. "
            "Set it via --api-key or environment variable.",
            err=True,
        )
        sys.exit(1)

    # Validate audience is provided for new campaigns
    if not campaign_id and not audience:
        click.echo(
            "Error: --audience is required when creating a new campaign.",
            err=True,
        )
        sys.exit(1)

    # The replaced draft's content is lost, so a code isn't enough
    if campaign_id and confirm_code is not None:
        click.echo(
            "Error: --confirm works only for a new draft. Nothing was written to "
            f"Mailchimp. Replacing draft {campaign_id} loses its present content, "
            "so a person has to run this command without --confirm in their own "
            "terminal and type yes.",
            err=True,
        )
        sys.exit(1)

    try:
        # Check everything first, so nobody is asked about a refused upload
        html_content = read_checked_html(html_file, subject, preview, title)

        # Show what would be written
        if campaign_id:
            click.echo(f"📧 Replace the Mailchimp draft campaign {campaign_id}")
            click.echo("   Audience: stays as set in that draft")
        else:
            click.echo("📧 Create a new Mailchimp draft campaign")
            click.echo(f"   Audience: {audience.upper()}")
        click.echo(f"   File: {html_file} ({len(html_content)} characters)")
        click.echo(f"   Subject: {subject}")
        click.echo(f"   Preview text: {preview}")
        if title:
            click.echo(f"   Internal title: {title}")
        click.echo(f"   Mailchimp list: {list_id}")
        click.echo()

        # Go on only after a yes to exactly this
        code = confirmation_code(
            html_content,
            file=str(html_file),
            audience=audience,
            subject=subject,
            preview=preview,
            title=title,
            list_id=list_id,
        )
        if campaign_id:
            if not person_says_yes(
                f"Replace draft {campaign_id}? Its present content, subject and "
                "preview text will be lost."
            ):
                sys.exit(1)
        elif confirm_code is None and at_terminal():
            if not person_says_yes("Write this draft to Mailchimp?"):
                sys.exit(1)
        elif confirm_code != code:
            if confirm_code is not None:
                click.echo("The --confirm code doesn't match what is shown above.")
            click.echo("Nothing was written to Mailchimp.")
            click.echo(
                "Show the lines above to a person. Only after their yes, run the "
                f"same command again with --confirm {code}"
            )
            sys.exit(1)

        # Initialize client and uploader
        client = MailchimpClient(api_key=api_key, list_id=list_id)
        uploader = NewsletterUploader(client)

        if campaign_id:
            # Update existing campaign
            click.echo("Updating campaign...")
            result = uploader.update(
                campaign_id=campaign_id,
                html_file=html_file,
                subject=subject,
                preview_text=preview,
                title=title,
                html_content=html_content,
            )
            click.echo(f"✓ Campaign updated (ID: {campaign_id})")
            success_message = "✅ DRAFT CAMPAIGN UPDATED SUCCESSFULLY"
        else:
            # Create new campaign
            click.echo("Creating campaign...")
            audience_type = AudienceType(audience)
            result = uploader.upload(
                html_file=html_file,
                audience=audience_type,
                subject=subject,
                preview_text=preview,
                title=title,
                html_content=html_content,
            )
            click.echo(f"✓ Campaign created (ID: {result['campaign_id']})")
            success_message = "✅ DRAFT CAMPAIGN CREATED SUCCESSFULLY"

        result_campaign_id = result["campaign_id"]
        web_id = result["web_id"]

        # Display results
        click.echo("\n" + "=" * 60)
        click.echo(success_message)
        click.echo("=" * 60)
        click.echo(f"Campaign ID: {result_campaign_id}")
        click.echo(f"Web ID: {web_id}")
        if not campaign_id:
            click.echo(f"Audience: {audience.upper()}")
        click.echo(f"Subject: {subject}")

        # Extract datacenter from API key for URL
        datacenter = api_key.split("-")[-1]
        click.echo("\n🔗 Edit in Mailchimp:")
        click.echo(
            f"   https://{datacenter}.admin.mailchimp.com/campaigns/edit?id={web_id}"
        )
        click.echo(
            "\n⚠️  This is a DRAFT - not sent yet. Review and send from Mailchimp."
        )

    except FileNotFoundError as e:
        click.echo(f"❌ Error: {e}", err=True)
        sys.exit(1)
    except Exception as e:
        click.echo(f"❌ Error: {e}", err=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
