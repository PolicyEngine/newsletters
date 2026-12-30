# PolicyEngine Newsletter Repository

This repository contains HTML templates for PolicyEngine newsletters sent via Mailchimp.

## Installation

```bash
pip install -e ".[dev]"
```

## Quick Start

1. Set your Mailchimp API key:
```bash
export MAILCHIMP_API_KEY="your-key-us5"
```

2. Create a newsletter HTML file in `editions/` (e.g., `2025-10-01-uk.html`)

3. Upload to Mailchimp as a draft:
```bash
upload-newsletter editions/2025-10-01-uk.html \
  --audience uk \
  --subject "Your Subject Line" \
  --preview "Preview text shown in inbox"
```

   It shows the file, audience, subject and preview text, and whether it creates a new draft or replaces one, and writes only after you type `yes`. Without a terminal it writes nothing. For a new draft it prints a code; after a person's yes, run the same command again with `--confirm CODE`. Replacing a draft with `--campaign-id` always takes a `yes` typed at a terminal.

4. Review the draft in Mailchimp and send when ready

## Audience Targeting

- `--audience uk` - UK subscribers only
- `--audience us` - All non-UK subscribers (includes US and missing country data)
- `--audience all` - All subscribers

## Subscriber scripts

These change subscribers in Mailchimp. Each one shows counts, then asks; only a `yes` typed at a terminal goes on. Run them with `--dry-run` to see the counts and change nothing.

- `scripts/sync_country_from_location.py` - Set a missing COUNTRY from Mailchimp's predicted location
- `scripts/assign_countries.py` - Set a missing COUNTRY from email domains and tags
- `scripts/add_uk_contacts.py` - Add UK subscribers, who must have agreed to get the newsletter. It never changes the status of someone already on the list

## Development

```bash
# Install with dev dependencies
pip install -e ".[dev]"

# Run tests
pytest

# Run tests with coverage
pytest --cov=newsletter_uploader --cov-report=term-missing

# Format code
black src/ tests/

# Lint code
ruff check src/ tests/
```

## Package Structure

- `src/newsletter_uploader/` - Python package
  - `mailchimp_client.py` - Mailchimp API client
  - `audience.py` - Audience targeting logic
  - `uploader.py` - Newsletter uploader
  - `cli.py` - Command-line interface
  - `confirm.py` - The question asked before anything changes in Mailchimp
- `tests/` - Test suite (93% coverage)
- `editions/` - Newsletter HTML files
- `.env` - Contains `MAILCHIMP_API_KEY` (gitignored)
