---
description: Create a newsletter from blog posts and event information
argument-hint: --posts post1,post2 [--event event-slug] [--audience uk|us]
---

Create a new newsletter HTML file from PolicyEngine research posts and optional event information.

## Usage

```bash
/create-newsletter --posts benefit-uprating-25,repealing-the-two-child-limit --audience uk
/create-newsletter --posts harris-ctc,tax-cuts-for-workers-act --audience us
```

## Process

1. **Parse arguments** from `$ARGUMENTS`:
   - `--posts`: Comma-separated list of blog post slugs
   - `--event`: Optional event slug (looks for matching .md file or Luma link)
   - `--audience`: Target audience (uk, us, or all) - defaults to all

2. **Resolve each post before writing**:
   - Read `../policyengine-app-v2/app/src/data/posts/posts.json` from the sibling app-v2 checkout.
   - Match each requested slug against the catalog's `filename` entries. Take the part of each filename before its first dot, lowercase it, and replace every `_` with `-`.
   - Use the exact `filename` from the matching entry under `../policyengine-app-v2/app/src/data/posts/articles/`. For example, `benefit-uprating-25` maps to `Benefit-uprating-25.md`, `repealing-the-two-child-limit` to `repealing_the_two_child_limit.md`, and `tax-cuts-for-workers-act` to `tax-cuts-for-workers-act.ipynb`.
   - If the sibling checkout or an article file is missing, or a slug has no unique catalog match, report the problem before drafting.
   - Find the most recent edition in `editions/` for the audience (`*-uk*.html` or `*-us*.html`). For `all`, take the most recent of either.
   - Pass the resolved article path, the site slug and that edition's path to the `newsletter-writer` subagent.
   - Generate a `class="pad"` section with key findings, an optional image and the teal button

3. **Compile newsletter** following "Newsletter Template Structure" in `CLAUDE.md`:
   - Copy that edition to a new file named `YYYY-MM-DD-{audience}.html` with the planned send date
   - Set the `<title>` and the header date to the send date in the audience's format (`7 December 2026` for UK, `December 1, 2026` for US)
   - Keep the header's teal PNG logo, pinned to its commit SHA
   - Put the event in the hero if `--event` provided; otherwise use the hero for the edition's headline
   - Replace the old sections and links. Update the "Also in this issue" jump links and their section anchors, and keep a divider row before each section.
   - Write the hidden preheader `<div>`, and use the same words for `--preview` when uploading
   - Commit and push any new images, then replace each `<commit-sha>` in image URLs with the full 40-character SHA of that pushed commit (never a branch name or `main`)
   - Keep the sign-off and all six Mailchimp merge tags: `*|ARCHIVE|*` in the header and the other five in the footer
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
