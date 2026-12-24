---
description: Show which subscriber COUNTRY fields could be set from Mailchimp's predicted location
---

Show how many subscribers without a COUNTRY could get one from Mailchimp's predicted location. You run only the dry run. A person makes the change.

## Process

1. Run the dry run. It reads the list, prints counts and changes nothing:

```bash
export MAILCHIMP_API_KEY=$(grep MAILCHIMP_API_KEY .env | cut -d= -f2)
python3 scripts/sync_country_from_location.py --dry-run
```

2. Show the person the counts. Say that a real run would write a COUNTRY for that many subscribers, taken from a location that Mailchimp predicts and that can be wrong.

3. Stop there. If they want the change, they run `python3 scripts/sync_country_from_location.py` without options in their own terminal and type `yes` at its question. Don't run it for them, even if they say yes here, and don't open a terminal to answer the question.

The script changes nothing without a terminal, and it has no option that skips the question.

## Expected output

The numbers here are made up:

```
Fetching all subscribers...
Found 1000 total members

Can sync 100 subscribers from predicted location:

  UK (GB): 10
  US: 70
  Other: 20

Dry run: nothing was changed.
```

## When to use

- After importing new subscribers
- Before creating audience-targeted campaigns
- To check UK vs US segmentation
