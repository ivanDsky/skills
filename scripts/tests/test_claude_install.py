"""claude_install.py against a throwaway HOME.

Run: python3 -m pytest scripts/tests/test_claude_install.py
(or `uv run --with pytest python -m pytest scripts/tests/test_claude_install.py`).
"""
import json
import os
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import claude_install  # noqa: E402

ORCA_GROUP = {"matcher": "*", "hooks": [{"type": "command", "command": "/orca/agent-hooks/claude-hook.sh"}]}
SUPERSET_GROUP = {"hooks": [{"type": "command", "command": "$SUPERSET_HOME_DIR/hooks/notify.sh"}]}


def snapshot_links(skills):
    return {p.name: os.readlink(p) for p in skills.iterdir() if p.is_symlink()}


def dir_names(path):
    return sorted(p.name for p in path.iterdir())


@pytest.fixture
def home(tmp_path, monkeypatch):
    """A HOME with omp's ~/.agents/skills (third-party skills the shared set names) and a
    ~/.claude like the one before the install."""
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setattr(claude_install, "find_bun", lambda: "/opt/bun")
    repo_skills = {p.name for p in (claude_install.REPO / "skills").iterdir()}
    for name in sorted(set(claude_install.SHARED_SKILLS) - repo_skills) + ["mole"]:
        (tmp_path / ".agents" / "skills" / name).mkdir(parents=True)
        (tmp_path / ".agents" / "skills" / name / "SKILL.md").write_text("---\nname: %s\n---\n" % name)
    claude = tmp_path / ".claude"
    skills = claude / "skills"
    skills.mkdir(parents=True)
    (claude / "settings.json").write_text(json.dumps({
        "model": "opus",
        "skillOverrides": {"deploy": "name-only"},
        "hooks": {"PreToolUse": [ORCA_GROUP], "UserPromptSubmit": [SUPERSET_GROUP]},
    }, indent=2))
    (skills / "implement").symlink_to("../../.agents/skills/implement")
    (skills / "mole").symlink_to("../../.agents/skills/mole")
    (skills / "work-tickets").symlink_to("/old/checkout/skills/work-tickets")
    (skills / "wrangler").mkdir()
    (skills / "wrangler" / "SKILL.md").write_text("unmanaged\n")
    (skills / "synced").mkdir()
    (claude / "CLAUDE.md").write_text("# Mine\n\nKeep this.\n")
    return tmp_path


def test_install_scopes_skills_then_uninstall_restores_the_original_home(home, capsys):
    claude = home / ".claude"
    skills = claude / "skills"
    store = home / ".local" / "share" / "ivandsky-skills"
    settings_before = json.loads((claude / "settings.json").read_text())
    links_before = snapshot_links(skills)

    claude_install.main(["install"])
    claude_install.main(["install"])
    out = capsys.readouterr().out

    installed = json.loads((claude / "settings.json").read_text())
    groups = installed["hooks"]["PreToolUse"]
    assert groups[0] == ORCA_GROUP and installed["hooks"]["UserPromptSubmit"] == [SUPERSET_GROUP]
    assert [h["command"] for h in groups[1]["hooks"]] == [
        "/opt/bun %s/hooks/claude/%s.ts" % (store, name) for name in claude_install.HOOKS
    ]
    assert installed["syncClaudeAiSkills"] is False and installed["disableBundledSkills"] is True
    assert installed["skillOverrides"] == {"deploy": "name-only", "plugin-authoring": "off"}
    assert (store / "hooks" / "pre" / "worker-guard.ts").is_file(), "the hook adapter imports ../pre"

    # ~/.claude/skills: the shared set only, into the store; real dirs survive.
    assert sorted(snapshot_links(skills)) == sorted(claude_install.SHARED_SKILLS)
    assert os.readlink(skills / "caveman") == str(store / "skills" / "caveman")
    assert (store / "skills" / "caveman" / "SKILL.md").is_file(), "omp-only skills resolve through the store"
    assert (store / "skills" / "goldfish-review" / "SKILL.md").is_file(), "skill:// works for uninstalled skills"
    assert (skills / "wrangler" / "SKILL.md").read_text() == "unmanaged\n"
    assert "wrangler is not a symlink" in out

    assert sorted(p.name for p in (claude / "agents").iterdir()) == [
        "goldfish.md", "reviewer.md", "scout.md", "security-reviewer.md", "sonic.md",
    ]
    note = (claude / "CLAUDE.md").read_text()
    assert note.startswith("# Mine\n\nKeep this.\n") and note.count(claude_install.BLOCK_BEGIN) == 1

    claude_install.main(["uninstall"])

    assert json.loads((claude / "settings.json").read_text()) == settings_before
    assert snapshot_links(skills) == links_before
    assert (claude / "CLAUDE.md").read_text() == "# Mine\n\nKeep this.\n"
    assert not (claude / "agents").exists()
    assert not claude_install.state_path().exists()
    assert not store.exists()
