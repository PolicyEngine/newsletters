"""Keep both Claude Code automation inventories in sync with the prompt files."""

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
