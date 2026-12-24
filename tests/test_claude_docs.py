"""Keep CLAUDE.md and the prompt files in sync with each other and the editions."""

import re
from pathlib import Path


def test_automation_inventories_list_all_prompts():
    root = Path(__file__).resolve().parents[1]
    prompts = root / ".claude"
    readme = (prompts / "README.md").read_text(encoding="utf-8")
    file_tree = readme.split("## File Structure", 1)[1].split("```", 2)[1]
    claude_doc = (root / "CLAUDE.md").read_text(encoding="utf-8")
    automation_section = claude_doc.split("## Claude Code Automations", 1)[1]
    entries = {
        line.split("`")[1].split()[0]
        for line in automation_section.splitlines()
        if line.startswith("- `")
    }

    for directory, prefix in (("agents", ""), ("commands", "/")):
        for prompt in sorted((prompts / directory).glob("*.md")):
            assert f"── {prompt.name}\n" in file_tree, prompt
            assert f"{prefix}{prompt.stem}" in entries, prompt


REFERENCE_EDITIONS = ("2026-12-07-uk.html", "2026-12-01-us.html")


def test_template_docs_match_the_reference_editions():
    """The styles the docs tell a builder to use are the ones both editions use."""
    root = Path(__file__).resolve().parents[1]
    claude_doc = (root / "CLAUDE.md").read_text(encoding="utf-8")
    section = claude_doc.split("## Newsletter Template Structure", 1)[1]
    section = section.split("### Notes for new editions", 1)[0]
    writer = (root / ".claude/agents/newsletter-writer.md").read_text(encoding="utf-8")
    template = writer.split("## Template Structure", 1)[1].split("```", 2)[1]
    media_query = section.split('<style type="text/css">', 1)[1].split("</style>")[0]
    palette = section.split("### Palette", 1)[1].split("### Images", 1)[0]

    styles = set(re.findall(r'style="([^"…]+)"', section + template))
    colours = set(re.findall(r"^\| `(#[0-9A-F]{6})`", palette, flags=re.MULTILINE))
    assert styles and colours

    for name in REFERENCE_EDITIONS:
        assert name in section and name in writer
        html = (root / "editions" / name).read_text(encoding="utf-8")
        assert (
            media_query.split()
            == html.split('<style type="text/css">', 1)[1].split("</style>")[0].split()
        )
        assert {
            style for style in styles if f'style="{style}"' not in html
        } == set(), name
        assert colours == set(re.findall(r"#[0-9A-F]{6}\b", html)), name


def test_preview_checks_match_the_reference_editions():
    """A correct edition passes the preview: it has every colour and tag checked for."""
    root = Path(__file__).resolve().parents[1]
    colour, tag = r"#[0-9A-F]{6}\b", r"\*\|[A-Z_:]+\|\*"

    for prompt in ("agents/newsletter-previewer.md", "commands/preview-newsletter.md"):
        checks = (root / ".claude" / prompt).read_text(encoding="utf-8")
        colours = set(re.findall(colour, checks))
        assert colours, prompt
        for name in REFERENCE_EDITIONS:
            html = (root / "editions" / name).read_text(encoding="utf-8")
            assert colours - set(re.findall(colour, html)) == set(), (prompt, name)
            assert set(re.findall(tag, checks)) == set(re.findall(tag, html)), (
                prompt,
                name,
            )
