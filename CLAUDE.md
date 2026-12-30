# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Repository Overview

This is a simple newsletter repository containing HTML email templates for PolicyEngine's Mailchimp campaigns. No build tools, testing frameworks, or development servers are needed - this is pure HTML/CSS.

## Repository Structure

```
newsletters/
├── editions/          # Newsletter HTML files (one per edition)
│   ├── 2024-10-29.html
│   └── 2024-11-04.html
├── assets/
│   ├── images/       # Newsletter image assets
│   └── styles.css    # Shared CSS (currently unused)
├── config/
│   └── mailchimp-settings.json  # API key configuration (not committed)
└── README.md
```

## Newsletter Template Structure

UK and US editions share one layout: a light grey page, a bordered white container and no gradients. This section describes it from the two December 2026 editions, `editions/2026-12-07-uk.html` (#47) and `editions/2026-12-01-us.html` (#45). Copy the latest edition for your audience (see "Creating New Newsletters").

The two audiences differ only in these details:

| Detail | UK | US |
|---|---|---|
| `<html lang>` | `en-GB` | `en` |
| `<title>` | `PolicyEngine UK &middot; 7 December 2026` | `PolicyEngine US &middot; December 1, 2026` |
| Date in the header | `7 December 2026` | `December 1, 2026` |
| Website link in the footer | `https://www.policyengine.org/uk`, shown as `policyengine.org/uk` | `https://www.policyengine.org/us`, shown as `policyengine.org` |

**Past layouts: don't copy from them.** The three October 2026 UK editions (`2026-10-20-uk.html`, `2026-10-26-uk.html` and `2026-10-29-uk.html`) have a dark page (`#0F1419`), a teal gradient hero and the `white.png` logo. So do `2025-12-09-uk-autumn-budget.html`, `2026-01-27-uk-scottish-budget.html` and the eight US editions from `2026-01-30-us.html` to `2026-05-19-us.html`. The other older editions vary, and some use Roboto and a blue palette (`#2C6496`).

### Head

- `<!DOCTYPE html>`, `<html>` with the audience's `lang`, UTF-8 and viewport metas, and a `<title>` with the send date.
- **Colour-scheme metas**: `<meta name="color-scheme" content="light">` and `<meta name="supported-color-schemes" content="light">`.
- **Font: Inter** from Google Fonts:
  ```html
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
  ```
  `<body>` sets `font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;` so clients that ignore the `<link>`, such as Gmail, use a system sans. The `h1`, the `h2`s and the header date repeat the stack. Classic Outlook for Windows (2007–2016) is the exception: caniemail notes that it ignores the stack for a font declared with `@font-face` and falls back to Times New Roman unless `mso-font-alt` sets the fallback, and neither December edition sets it. The link loads weights 400 to 700, so don't ask for 800.
- **Mobile media query**: apart from the font `<link>`, the only CSS outside inline `style` attributes is one block in `<head>`. It overrides inline values with `!important`. Both editions use the same block:
  ```html
  <style type="text/css">
      @media only screen and (max-width: 620px) {
          .container { width: 100% !important; }
          .pad { padding-left: 22px !important; padding-right: 22px !important; }
          .h1 { font-size: 26px !important; line-height: 1.2 !important; }
      }
  </style>
  ```

### Layout, top to bottom

The layout is nested tables with inline styles.

1. `<body>` with `margin: 0; padding: 0; background-color: #F2F4F7;` and the font stack above.
2. **Hidden preheader**, first thing in `<body>`: `<div style="display: none; max-height: 0; overflow: hidden; font-size: 1px; line-height: 1px; color: #F2F4F7;">…</div>`. See the preview-text note below.
3. An outer full-width table (`background-color: #F2F4F7`) whose centred cell (`padding: 28px 12px 40px 12px;`) holds the `class="container"` table: `width="600"` and `style="max-width: 600px; width: 100%; background-color: #FFFFFF; border: 1px solid #E2E8F0;"`. Items 4 to 9 are rows of this table, and each content cell has `class="pad"`.
4. **Header row**, `padding: 24px 40px 18px 40px; border-bottom: 3px solid #319795;`: the `teal.png` logo on the left (`width="106" height="22"`). On the right, 12px in `#64748B`, the send date, `&middot;` and a "View in browser" link to `*|ARCHIVE|*`.
5. **Hero**, `padding: 36px 40px 8px 40px;`: an eyebrow, the `h1` (`class="h1"`, 30px, weight 700, `line-height: 1.2`, `#1D4044`, `letter-spacing: -0.01em`), body paragraphs and an image.
6. **Callout panel** below the hero, `padding: 10px 40px 0 40px;`: a nested table cell with `background-color: #E6FFFA; border-left: 3px solid #319795; padding: 16px 16px;`. In both editions it holds an eyebrow and a table of headline figures: 13px cells, 11px weight-700 column headings and `border-top: 1px solid #B2F5EA` between rows. A button follows the panel.
7. **"Also in this issue:" jump links**, in the same cell as the panel: 13px `#64748B`, with links styled `color: #319795; text-decoration: none; font-weight: 500;`. Each `href` points at an `<a name="…"></a>` anchor at the top of a later section. Keep the links and anchors in step.
8. **Sections**, one `<tr>` per item with `padding: 24px 40px 0 40px;`. A divider row comes before nearly every one: `padding: 28px 40px 0 40px;` around a full-width table whose one cell has `border-top: 1px solid #E2E8F0; font-size: 1px; line-height: 1px;` and holds `&nbsp;`. A section can hold:
   - an eyebrow: 11px, weight 700, uppercase, `letter-spacing: 0.14em`, `#2C7A7B` (e.g. `Energy bills &middot; January 2027`);
   - an `h2` title: 20px, weight 600, `line-height: 1.3`, `#1D4044`. When it links to a page, the link is `#1D4044` with no underline and ends `&nbsp;<span style="color: #319795;">&rarr;</span>`;
   - body paragraphs: 15px, `line-height: 1.6`, `#475569`, with figures in `<strong style="color: #1D4044;">`;
   - bullets: a table of rows, each a `width="16"` cell with `&bull;` in `#319795` and a 14px or 15px `#475569` text cell;
   - a linked image: `width="520"` and `style="width: 100%; max-width: 520px; height: auto; display: block; border-radius: 8px; border: 1px solid #E2E8F0;"`, with `alt` text that states what the image shows, figures included, and optionally a 13px `#64748B` caption below;
   - a left-aligned button, coloured on the table cell:
     ```html
     <table cellpadding="0" cellspacing="0" style="margin: 18px 0 0 0;">
         <tr>
             <td bgcolor="#319795" style="background-color: #319795; border-radius: 4px; padding: 11px 20px;"><a href="…" style="color: #FFFFFF; text-decoration: none; font-weight: 700; font-size: 14px; display: inline-block;">Explore the dashboard &rarr;</a></td>
         </tr>
     </table>
     ```
   - inline links in body text: `color: #319795; font-weight: 500; text-decoration: none;`.
9. **Sign-off**, the container's last row, `padding: 32px 40px 36px 40px;`: `Best wishes,<br>`, then the team name in `#1D4044`, weight 700.
10. **Footer**, a second `class="container"` table with no background or border, below the first. Its cell is centred, 12px, `line-height: 1.7`, `#64748B`:
    - one sentence on what PolicyEngine does;
    - links in `#319795` with `margin: 0 10px`: X (`https://x.com/ThePolicyEngine`), LinkedIn (`https://www.linkedin.com/company/thepolicyengine`), the website and "Forward to a colleague" (`*|FORWARD|*`);
    - the subscriber lines:
      ```html
      We sent this email to <a href="mailto:*|EMAIL|*" style="color: #64748B;">*|EMAIL|*</a>
      &middot; <a href="*|UNSUB|*" style="color: #64748B;">Unsubscribe</a>
      &middot; <a href="*|UPDATE_PROFILE|*" style="color: #64748B;">Update preferences</a><br>
      <span style="color: #94A3B8;">*|LIST:ADDRESSLINE|*</span>
      ```

Keep all six Mailchimp merge tags: `*|ARCHIVE|*` in the header, and `*|FORWARD|*`, `*|EMAIL|*`, `*|UNSUB|*`, `*|UPDATE_PROFILE|*` and `*|LIST:ADDRESSLINE|*` in the footer.

### Palette

Hard-code these hex values inline. Don't use CSS variables: caniemail lists Gmail as unable to declare custom properties and most Outlook clients as not supporting them. Most values are `@policyengine/ui-kit` tokens (`src/theme/tokens.css`), named here so new shades come from the same scales.

| Hex | ui-kit token | Used for |
|---|---|---|
| `#F2F4F7` | `--color-gray-100` | page background and preheader text |
| `#FFFFFF` | none on the scales (semantic `--background`, `--card`) | container background; button text |
| `#1D4044` | `--color-teal-900` | titles, `<strong>` figures, sign-off name |
| `#2C7A7B` | `--color-teal-600` | eyebrow labels |
| `#319795` | `--color-teal-500` | header line, links, arrows, bullets, buttons, callout panel's left border |
| `#B2F5EA` | `--color-teal-100` | row dividers in the callout panel |
| `#E6FFFA` | `--color-teal-50` | callout panel background |
| `#475569` | `--color-gray-600` | body text |
| `#64748B` | `--color-gray-500` | header date, captions, jump-link line, footer text |
| `#94A3B8` | `--color-gray-400` | footer postal address |
| `#E2E8F0` | `--color-gray-200` | container border, section dividers, image borders |

### Images

Every `src` is an absolute `raw.githubusercontent.com` URL pinned to a full 40-character commit SHA, never a branch name:

- **Edition images**: `https://raw.githubusercontent.com/PolicyEngine/newsletters/<commit-sha>/assets/images/<name>.png`. A commit can't contain its own SHA, so commit and push the images first, then point the HTML at that commit. Images in one edition can carry different SHAs.
- **Logo**: the teal PNG from policyengine-app-v2, pinned the same way: `https://raw.githubusercontent.com/PolicyEngine/policyengine-app-v2/2e38710033e846461217291328a3748d1cd45de7/app/public/assets/logos/policyengine/teal.png`.

A branch URL stops working once the branch is deleted after merge, and a `main` URL changes if the file is replaced later. A pinned URL keeps showing what was sent.

### Notes for new editions

These came from the independent review of #31 (2026-10-27).

- **Make the hidden preheader match the campaign's preview text.** The preheader `<div>` text must be the same words as the Mailchimp campaign's preview text (the uploader's `--preview`, or the preview set in Mailchimp). If you change one, change the other. In #31 they differed: the file says "On Budget day at 4:30pm, we'll present our first estimates and take your questions." while the campaign's preview was "We'll present our first estimates on Budget day and take your questions."
- **Give every `linear-gradient` a solid `background-color` fallback.** The current layout has no gradients. If you add one, caniemail lists no `linear-gradient` support in any Outlook client at the latest version it tested: Windows desktop 2007–2019 (where gradients need VML), Windows Mail, Outlook.com, and the Mac, iOS and Android apps. Without a fallback the element has no background there. Put `background-color` after the `background` shorthand, because the shorthand resets it.

These came from the independent review of #45 (2026-12-13).

- **Check a named county's full ACA premium against the marketplace's own figure for that county.** The model and the ACA calculator give each rating area one benchmark premium, so a county's figure can differ from what insurers charge there. In the December 1, 2026 US edition, the figures were 15% too high for Harris County, 12% too high for Lebanon County and 19% too low for San Benito County (see `editions/2026-12-01-us-errata.md`). For HealthCare.gov states, read the county's second-lowest-cost silver plan from CMS's landscape file (`https://data.healthcare.gov/datafile/py<year>/individual_market_medical.zip`). For states with their own marketplace, use that marketplace's table, such as Pennie's benchmark by county or Covered California's rates by county. Figures after the credit are a share of income, so they hold while the published premium stays above that share.
- **When a chart shows a state that hasn't expanded Medicaid, check what it draws below the poverty line.** People there qualify for neither Medicaid nor the credit, so a line at $0 reads as free coverage.
- **Record errors in a sent edition beside it.** Keep the edition file byte for byte as sent. Put corrections in `editions/<edition>-errata.md`.

### Links

Every link goes to policyengine.org, never to the address of the platform that hosts a page (Max, 2026-10-29: "never share vercel links publicly - should always be on policyengine.org, esp in newsletters"). A sent email can't be corrected.

- **Never link** `*.vercel.app`, `vercel.com`, `policyengine.github.io`, `theaxiomfoundation.github.io`, `*.netlify.app`, `*.pages.dev`, `*.modal.run`, `*.run.app` or `*.appspot.com`. Dashboards and microsites live at their policyengine.org route, for example `https://www.policyengine.org/us/ballot-measures-2026`. `website/src/data/appZoneRoutes.ts` in policyengine-app-v2 lists every route.
- **Curl each route for 200 before you upload.** If a route isn't live yet, get its appZoneRoutes PR merged and deployed before the send, or cut the link. Never swap in the Vercel URL to make a link work: that is how `2026-10-29-us.html` went out with seven `ballot-measures-2026.vercel.app` links.
- Other people's sites stay as they are, including their own `github.io` pages (for example `fhoces.github.io`).
- **Enforced:**
  - `upload-newsletter` refuses HTML, a subject line, preview text or a campaign title that carries any of these hosts. It runs the check before it calls Mailchimp, for new campaigns and for `--campaign-id` updates, so nothing reaches Mailchimp.
  - The CI lint fails any edition or Markdown social post dated 2026-10-30 or later (or undated) that links one. It also fails if the checker itself crashes.
  - The check (`src/newsletter_uploader/hosting_links.py`) reads a host the way a browser or reader does. It decodes HTML entities and percent-escapes, drops tabs and newlines inside a URL attribute such as `href` or `src`, reads link text through inline tags such as `<wbr>` and `<span>`, and folds Unicode dots (such as `。`), full-width letters and invisible characters. It also counts a host that shows only as link text.
- A reviewed exception goes in `ALLOWED_HOSTS` in that file.

## Creating New Newsletters

**IMPORTANT: Always start from the most recent newsletter for your audience as a template.** The template structure evolves over time, so copying from the latest edition ensures you use current styling, layout patterns, and best practices.

1. Find the most recent newsletter for your audience in `editions/` (sorted by date): `*-uk*.html` or `*-us*.html`. For an all-audience newsletter, take the most recent of either.
2. Copy it as a new file with date format: `YYYY-MM-DD-{audience}.html` (e.g., `2025-12-02-uk.html`)
3. Replace the old content and links, and keep the jump links and their anchors in step. Preserve:
   - Inline styles for email client compatibility
   - Responsive table layout in footer (Mailchimp CAN-SPAM compliance)
   - All six Mailchimp merge tags: `*|ARCHIVE|*` in the header and the other five in the footer
   - External assets use full URLs pinned to a commit SHA (no relative paths; see "Images" above)
   - The hidden preheader matches the campaign's preview text
   - Every link goes to policyengine.org, never a hosting address (see "Links" above)

## Email Compatibility

### ⚠️ CRITICAL: All Images Must Use Absolute URLs

**NEVER use relative paths** like `../assets/images/...` or `./images/...` in newsletters.

Email clients fetch images from URLs - they cannot resolve relative paths. Always use absolute URLs:

```html
<!-- ❌ WRONG - will show broken image -->
<img src="../assets/images/dashboard.png">

<!-- ✅ CORRECT - absolute URL pinned to the commit that added the image -->
<img src="https://raw.githubusercontent.com/PolicyEngine/newsletters/<commit-sha>/assets/images/dashboard.png">
```

Use a full commit SHA, not a branch name or `main`; see "Images" under "Newsletter Template Structure".

### Other Email Compatibility Rules

- **No CSS files**: styles are inline, apart from the mobile media-query `<style>` block and the Google Fonts `<link>` in `<head>`
- **Limited CSS**: Avoid modern CSS features (flexbox, grid)
- **Table layouts**: Use tables for complex layouts (email clients don't support modern layout)
- **No JavaScript**: Email clients block JavaScript
- **External images**: Use full URLs for all images
- **Responsive design**: Use media queries in `<style>` tags for mobile
- **Logo format**: use the PNG logo (the template's `teal.png`), not SVG; Outlook and some other clients block SVGs

## File Naming Conventions

- Newsletter editions: `YYYY-MM-DD-{audience}.html` (e.g., `2026-10-20-uk.html`). The file name carries the planned date and isn't renamed if the send moves; the `<title>` and header carry the send date (`2026-10-20-uk.html` is dated 21 October, `2026-10-26-uk.html` 27 October).
- Images: Descriptive names in `assets/images/`

## Configuration

- `config/mailchimp-settings.json` contains API key (gitignored, template provided)
- `.env` file contains `MAILCHIMP_API_KEY` for the upload script
- No build configuration needed

## Uploading to Mailchimp

This repo includes a Python package (`newsletter_uploader`) with full test coverage.

### Installation

```bash
pip install -e ".[dev]"
export MAILCHIMP_API_KEY="your-key-us5"
```

### Usage

```bash
# UK subscribers only
upload-newsletter editions/2025-10-01-uk.html \
  --audience uk \
  --subject "UK Happy Hour Tomorrow + New Research" \
  --preview "Join us for drinks and discussion"

# US (non-UK) subscribers
upload-newsletter editions/2025-01-15-us.html \
  --audience us \
  --subject "New US Policy Analysis" \
  --preview "Latest research on tax reforms"

# All subscribers
upload-newsletter editions/2025-01-01-global.html \
  --audience all \
  --subject "PolicyEngine Year in Review" \
  --preview "Our 2024 impact and progress"
```

**Audience targeting:**
- `--audience uk` - Only UK subscribers (COUNTRY = "United Kingdom")
- `--audience us` - All non-UK subscribers (COUNTRY ≠ "United Kingdom") - includes US and missing country data
- `--audience all` - All subscribers (no filtering)

The command creates a **draft campaign** (not sent) that you can review, test, and send from the Mailchimp web interface.

### Ask a person first

These commands ask for a person's yes before they change Mailchimp. They can't check who answers: an agent could pass the code itself, and a program that imitates a terminal could type the yes. So wait for the person, every time.

- `upload-newsletter` shows the file, audience, subject and preview text, and whether it creates a new draft or replaces the one given by `--campaign-id`. At a terminal it then asks. Without one, as when an agent runs it, it writes nothing and exits 1.
  - **New draft:** it also prints a code. Show the lines to the person and wait. After their yes, run the same command again with `--confirm CODE`. The code fits only that file, audience, subject, preview text, title and list: if any of them changes, show the new lines and ask again.
  - **Replacing a draft:** the old draft's content is lost, so `--confirm` is refused. Give the person the full command. They run it in their own terminal and type `yes`.
- `scripts/sync_country_from_location.py`, `scripts/assign_countries.py` and `scripts/add_uk_contacts.py` change subscribers. An agent runs them only with `--dry-run`, which shows counts and changes nothing. A person makes the change, in their own terminal, by typing `yes`. Never answer that question for them.
- `scripts/add_uk_contacts.py` never changes the status of someone who is already on the list.

### Updating Existing Drafts

**IMPORTANT:** When making changes to a newsletter that has already been uploaded to Mailchimp, **update the existing campaign** instead of creating a new one. Use `upload-newsletter` with `--campaign-id`, which runs the same checks as a new upload (see "Links"). A person runs it in their own terminal and types `yes`, because the draft's old content is lost:

```bash
upload-newsletter editions/your-newsletter.html \
  --campaign-id existing-campaign-id \
  --subject "Same subject" \
  --preview "Same preview text as the hidden preheader"
```

Don't PUT the HTML to Mailchimp's `/content` endpoint yourself; that skips the checks.

To delete an accidentally created duplicate campaign:
```python
import requests

API_KEY = "your-api-key"
SERVER = "us5"  # from API key suffix
CAMPAIGN_ID = "duplicate-campaign-id"

url = f"https://{SERVER}.api.mailchimp.com/3.0/campaigns/{CAMPAIGN_ID}"
requests.delete(url, auth=("anystring", API_KEY))
```

### Development

```bash
# Run tests (93% coverage)
pytest -v

# Format and lint
black src/ tests/
ruff check src/ tests/
```

The package is structured with:
- `src/newsletter_uploader/` - Core package modules
- `tests/` - Comprehensive test suite
- CI runs on GitHub Actions for Python 3.11 and 3.15

## Claude Code Automations

Custom subagents and slash commands for newsletter workflow (see `.claude/README.md` for details):

**Subagents:**
- `newsletter-writer` - Converts research posts to newsletter HTML sections
- `campaign-analyzer` - Analyzes Mailchimp performance data
- `newsletter-previewer` - Opens newsletter HTML in a browser, captures screenshots, and checks for common email compatibility issues

**Slash Commands:**
- `/create-newsletter --posts post1,post2 --event event-slug --audience uk`
- `/campaign-stats 2024-10-29`
- `/sync-countries` (shows counts only; a person makes the change)
- `/upload-draft editions/file.html --audience uk --subject "..." --preview "..."` (waits for a person's yes)
- `/preview-newsletter editions/file.html`

Example workflow:
```bash
# Generate newsletter from research posts
/create-newsletter --posts benefit-uprating-25,repealing-the-two-child-limit --audience uk

# Upload to Mailchimp
/upload-draft editions/2025-10-02-uk.html --audience uk --subject "..." --preview "..."

# Check performance later
/campaign-stats 2025-10-02
```
