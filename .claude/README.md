# Claude Code Configuration

Custom subagents and slash commands for PolicyEngine newsletter management.

## Subagents

### newsletter-writer
Converts PolicyEngine research posts into email-compatible newsletter HTML sections.

**Usage:**
- Automatically invoked when creating newsletter sections
- Reads research posts in Markdown files and Jupyter notebooks
- Generates styled HTML with key findings
- Maintains brand colors and email compatibility

**Example:**
```
Use newsletter-writer to create a section for Benefit-uprating-25.md
```

### campaign-analyzer
Analyzes Mailchimp campaign performance and provides data-driven recommendations.

**Usage:**
- Fetches campaign statistics from Mailchimp API
- Identifies performance trends
- Suggests optimization strategies

**Example:**
```
Use campaign-analyzer to analyze our last 6 months of newsletters
```

### newsletter-previewer
Opens newsletter HTML in a browser, captures screenshots, and checks for common email compatibility issues.

**Usage:**
- Opens HTML in browser for visual review
- Takes screenshots at desktop (700px) and mobile (320px) widths
- Checks the HTML against the email compatibility checklist
- Checks links and images

**Example:**
```
Use newsletter-previewer to preview editions/2025-10-02-uk.html
```

## Slash Commands

### /create-newsletter
Generate a complete newsletter from blog posts and events.

```bash
/create-newsletter --posts benefit-uprating-25,repealing-the-two-child-limit --audience uk
```

Creates a new HTML file in `editions/` with:
- Event hero section (if --event provided)
- Research sections from blog posts
- Proper styling and email compatibility

### /campaign-stats
Quick campaign performance stats by date.

```bash
/campaign-stats 2024-10-29
```

Shows:
- Open and click rates
- Top performing links
- Comparison to averages

### /sync-countries
Sync subscriber COUNTRY field from Mailchimp predicted location.

```bash
/sync-countries
```

Shows how many subscribers without a COUNTRY would get one from Mailchimp's predicted location. It runs only the dry run, which changes nothing. To make the change, a person runs the script in their own terminal and answers its question.

### /upload-draft
Upload newsletter to Mailchimp as draft campaign.

```bash
/upload-draft editions/2025-10-02-uk.html --audience uk --subject "..." --preview "..."
```

Shows the file, audience, subject and preview text, and whether it creates a new draft or replaces one. It creates a new draft only after a person says yes. To replace a draft, it gives the person the command to run themselves. It never sends or schedules.

### /preview-newsletter
Preview newsletter with screenshots and validation.

```bash
/preview-newsletter editions/2025-10-02-uk.html
```

Runs `newsletter-previewer` on the supplied HTML file.

## File Structure

```
.claude/
├── agents/
│   ├── newsletter-writer.md
│   ├── campaign-analyzer.md
│   └── newsletter-previewer.md
├── commands/
│   ├── create-newsletter.md
│   ├── campaign-stats.md
│   ├── sync-countries.md
│   ├── upload-draft.md
│   └── preview-newsletter.md
└── README.md (this file)
```

## Adding New Commands

1. Create `.md` file in `.claude/commands/`
2. Add YAML frontmatter with description and argument hints
3. Write command documentation/instructions
4. Command name = filename without `.md`

## Adding New Subagents

1. Create `.md` file in `.claude/agents/`
2. Add YAML frontmatter with name, description, and tools
3. Write detailed system prompt for the subagent
4. Subagent will be invoked automatically when matching its description
