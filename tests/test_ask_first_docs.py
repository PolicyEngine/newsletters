"""The command instructions tell an agent to wait for a person's yes."""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def commands(path):
    """Lines inside the file's fenced bash blocks."""
    text = (ROOT / path).read_text(encoding="utf-8")
    return "\n".join(re.findall(r"```bash\n(.*?)```", text, flags=re.DOTALL))


def test_sync_countries_runs_only_the_dry_run():
    runs = [
        line
        for line in commands(".claude/commands/sync-countries.md").splitlines()
        if line.startswith("python3 scripts/")
    ]
    assert runs == ["python3 scripts/sync_country_from_location.py --dry-run"]


def test_no_doc_offers_a_yes_option():
    docs = [ROOT / "CLAUDE.md", ROOT / "README.md", *(ROOT / ".claude").rglob("*.md")]
    assert [str(d) for d in docs if "--yes" in d.read_text(encoding="utf-8")] == []


def test_upload_draft_waits_for_a_yes_before_confirming():
    path = ".claude/commands/upload-draft.md"
    text = (ROOT / path).read_text(encoding="utf-8")
    first, second = [
        line
        for line in commands(path).splitlines()
        if line.startswith("upload-newsletter $ARGUMENTS")
    ]
    assert "--confirm" not in first
    assert "--confirm" in second
    between = text.split(first + "\n", 1)[1].split(second, 1)[0]
    assert "wait" in between.lower()


def test_upload_draft_leaves_a_replacement_to_the_person():
    text = (ROOT / ".claude/commands/upload-draft.md").read_text(encoding="utf-8")
    replacing = text.split("## Replacing a draft\n", 1)[1].split("\n## ", 1)[0]
    assert "in their own terminal" in replacing
    assert "Don't run it for them" in replacing
    assert "```" not in replacing
