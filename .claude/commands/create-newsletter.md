---
description: Create a newsletter from blog posts and event information
argument-hint: --posts post1,post2 [--event event-slug] [--audience uk|us]
---

Create a new newsletter HTML file from PolicyEngine research posts and optional event information.

## Usage

```bash
/create-newsletter --posts uk-carbon-tax,uk-vat --event nov-3-london --audience uk
/create-newsletter --posts harris-ctc,trump-tax --audience us
```

## Process

1. **Parse arguments** from `$ARGUMENTS`:
   - `--posts`: Comma-separated list of blog post slugs
   - `--event`: Optional event slug (looks for matching .md file or Luma link)
   - `--audience`: Target audience (uk, us, or all) - defaults to all

2. **Choose the layout and write sections**:
   - Select the UK or US layout for the audience. For `all`, choose the layout that fits the content.
   - Find the most recent edition in `editions/` for that layout (`*-uk*.html` or `*-us*.html`)
   - Find each post in `../policyengine-app/src/posts/articles/`
   - Give the post and selected edition paths to the `newsletter-writer` subagent to generate a section with key findings and an optional image

3. **Compile newsletter** following "Newsletter Template Structure" in `CLAUDE.md`:
   - Copy the selected edition to a new file named `YYYY-MM-DD-{audience}.html` with the planned send date
   - Set the `<title>` and the header date to the send date in the selected edition's date format
   - Keep the header's pinned PNG logo (`white.png` for UK, `teal.png` for US)
   - Put the event in the hero if `--event` provided; otherwise use the hero for the edition's headline
   - Replace the old sections and links. Update the jump links and their section anchors when present.
   - Write the hidden preheader `<div>`, and use the same words for `--preview` when uploading
   - Commit and push any new images, then replace each `<commit-sha>` in image URLs with the full 40-character SHA of that pushed commit (never a branch name or `main`)
   - Keep the sign-off and the selected layout's Mailchimp merge tags, including `*|ARCHIVE|*` in the US header and `*|FORWARD|*` in the US footer
   - Run `bash scripts/lint-newsletters.sh`

4. **Show result**:
   - Path to generated file
   - Preview of content
   - Next steps: upload with `upload-newsletter` command

## Example Output

```
✅ Newsletter created: editions/2025-10-02-uk.html

Sections included:
  • Event: PolicyEngine 2.0 Launch
  • Research: Carbon tax and dividend analysis
  • Research: VAT threshold impact study

Next steps:
  upload-newsletter editions/2025-10-02-uk.html --audience uk --subject "..." --preview "..."
```
