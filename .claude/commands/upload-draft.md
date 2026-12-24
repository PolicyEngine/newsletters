---
description: Upload newsletter to Mailchimp as a draft campaign
argument-hint: <html-file> --audience <uk|us|all> --subject "..." --preview "..."
---

Upload a newsletter HTML file to Mailchimp as a draft campaign with audience targeting, after a person says yes.

## Usage

```bash
/upload-draft editions/2025-10-02-uk.html --audience uk --subject "Subject line" --preview "Preview text"
```

## Process

1. Ask for any required field that is missing.

2. Run the command without `--confirm`. It checks the file, shows what it would write, writes nothing, prints a code and exits 1:

```bash
upload-newsletter $ARGUMENTS
```

3. Show the person all of it: the file, the audience, the subject, the preview text, and whether it creates a new draft or replaces the one with that number. If it replaces one, say that the draft's present content, subject and preview text will be overwritten. Ask whether to go on, then stop and wait for their answer. The request to run this command isn't that yes, because they hadn't seen these lines yet.

4. Only after their yes, run the same command with the code it printed:

```bash
upload-newsletter $ARGUMENTS --confirm <code>
```

   If anything has changed since, the code no longer fits and nothing is written. Show the new lines and ask again.

5. Show the Mailchimp edit URL. The command never sends or schedules; a person does that in Mailchimp.

## Arguments

- `html-file`: Path to newsletter HTML file (required)
- `--audience`: Target audience - `uk`, `us`, or `all` (required)
  - `uk`: Only UK subscribers (COUNTRY = "United Kingdom")
  - `us`: All non-UK subscribers (COUNTRY ≠ "United Kingdom")
  - `all`: All subscribers
- `--subject`: Email subject line (required)
- `--preview`: Preview text shown in inbox (required). Use the same words as the edition's hidden preheader `<div>`
- `--title`: Optional internal campaign title (defaults to filename)
- `--campaign-id`: Replace this existing draft instead of creating a new one. Its audience stays as set in the draft

## Example

```bash
/upload-draft editions/2025-10-02-uk.html \
  --audience uk \
  --subject "Join us for PolicyEngine 2.0 launch • 3 November in London" \
  --preview "Register for our flagship event at Central Hall Westminster. Plus: happy hour tonight, and new research on carbon taxes and VAT."
```

The first run shows (the code is made up):
```
📧 Create a new Mailchimp draft campaign
   Audience: UK
   File: editions/2025-10-02-uk.html (11699 characters)
   Subject: Join us for PolicyEngine 2.0 launch • 3 November in London
   Preview text: Register for our flagship event at Central Hall Westminster. Plus: happy hour tonight, and new research on carbon taxes and VAT.

Nothing was written to Mailchimp.
Show the lines above to a person. Only after their yes, run the same command again with --confirm 0123456789ab
```

After the person's yes, the second run ends with:
```
Creating campaign...
✓ Campaign created (ID: 56788b0d71)

============================================================
✅ DRAFT CAMPAIGN CREATED SUCCESSFULLY
============================================================
Campaign ID: 56788b0d71
Web ID: 10142265
Audience: UK
Subject: Join us for PolicyEngine 2.0 launch • 3 November in London

🔗 Edit in Mailchimp:
   https://us5.admin.mailchimp.com/campaigns/edit?id=10142265

⚠️  This is a DRAFT - not sent yet. Review and send from Mailchimp.
```
