"""Check the Claude Code automation inventories and post lookup instructions."""

import json
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
PROMPTS = ROOT / ".claude"


@pytest.mark.parametrize(
    ("directory", "label", "prefix"),
    [("agents", "Subagents", ""), ("commands", "Slash Commands", "/")],
)
def test_automation_inventories_list_all_prompts(directory, label, prefix):
    prompts = [
        prompt for prompt in (PROMPTS / directory).glob("*.md") if prompt.is_file()
    ]

    readme = (PROMPTS / "README.md").read_text(encoding="utf-8")
    file_tree = readme.split("## File Structure\n", 1)[1].split("```", 2)[1]
    branch = re.search(
        rf"^[├└]── {directory}/\n((?:[│ ]   [├└]── .+\n)*)",
        file_tree,
        re.MULTILINE,
    )
    assert branch is not None, f".claude/README.md has no {directory}/ branch"
    filenames = {line.split("── ", 1)[1] for line in branch[1].splitlines()}
    expected_filenames = {prompt.name for prompt in prompts}
    assert (
        filenames == expected_filenames
    ), f".claude/README.md {directory}/ inventory differs from the prompt files"

    claude_doc = (ROOT / "CLAUDE.md").read_text(encoding="utf-8")
    automation_section = claude_doc.split("## Claude Code Automations\n", 1)[1]
    automation_section = automation_section.split("\n## ", 1)[0]
    listing = re.search(
        rf"^\*\*{label}:\*\*\n((?:[ \t]*\n|[ \t]*- .+\n?)*)",
        automation_section,
        re.MULTILINE,
    )
    assert listing is not None, f"CLAUDE.md has no {label} list under automations"
    entries = {
        entry.strip("`")
        for entry in re.findall(r"^[ \t]*- (\S+)", listing[1], re.MULTILINE)
    }
    expected_entries = {f"{prefix}{prompt.stem}" for prompt in prompts}
    assert (
        entries == expected_entries
    ), f"CLAUDE.md {label} inventory differs from the prompt files"


@pytest.fixture
def post_catalog():
    catalog = Path(__file__).with_name("fixtures") / "posts.json"
    return json.loads(catalog.read_text(encoding="utf-8"))


def resolve_post_filename(catalog, slug):
    matches = []
    for post in catalog:
        filename = post["filename"]
        if filename.partition(".")[0].lower().replace("_", "-") == slug:
            matches.append(filename)
    if len(matches) != 1:
        raise ValueError(
            f"Expected one catalog match for {slug!r}, found {len(matches)}"
        )
    return matches[0]


@pytest.mark.parametrize(
    ("slug", "filename"),
    [
        ("benefit-uprating-25", "Benefit-uprating-25.md"),
        ("repealing-the-two-child-limit", "repealing_the_two_child_limit.md"),
        ("tax-cuts-for-workers-act", "tax-cuts-for-workers-act.ipynb"),
    ],
)
def test_resolve_post_filename(post_catalog, slug, filename):
    assert resolve_post_filename(post_catalog, slug) == filename


@pytest.mark.parametrize(("slug", "count"), [("missing-post", 0), ("example-post", 2)])
def test_resolve_post_filename_requires_a_unique_match(post_catalog, slug, count):
    with pytest.raises(
        ValueError, match=rf"catalog match for '{slug}', found {count}$"
    ):
        resolve_post_filename(post_catalog, slug)


def test_create_newsletter_documents_post_lookup():
    prompt = (PROMPTS / "commands" / "create-newsletter.md").read_text(encoding="utf-8")
    lookup = prompt.split("**Resolve each post before writing**:", 1)[1]
    lookup = " ".join(lookup.split("\n3. ", 1)[0].split())
    assert (
        "Match each requested slug against the catalog's `filename` entries. "
        "Take the part of each filename before its first dot, lowercase it, "
        "and replace every `_` with `-`."
    ) in lookup
    assert (
        "a slug has no unique catalog match, report the problem before drafting."
    ) in lookup
