"""update_claude.py on a small repo and a throwaway HOME.

Run: python3 -m pytest scripts/tests/test_update_claude.py
"""
import json
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import update_claude as uc  # noqa: E402


def put(path, text, mode=0o644):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    path.chmod(mode)


@pytest.fixture
def env(tmp_path, monkeypatch):
    repo, home = tmp_path / "repo", tmp_path / "home"
    put(repo / "skills/start/SKILL.md", "omp start\n")
    put(repo / "skills/start/scripts/run.sh", "echo skill://start\n", 0o755)
    put(repo / "skills/start/scripts/look.js", "omp only\n")
    put(repo / "skills/tdd/SKILL.md", "see skill://start, skill://start/references/a.md. ~/.agents/skills/tdd\n")
    put(repo / "skills/ask-agent/SKILL.md", "omp only\n")
    put(repo / "claude/skills/start/SKILL.md", "claude start\n")
    put(repo / "claude/agents/scout.md", "scout\n")
    put(repo / "claude/CLAUDE.md", "rules\n")
    put(repo / "claude/versions.json", json.dumps({"start/SKILL.md": uc.blob_id(b"omp start\n")}))
    put(home / ".agents/skills/caveman/SKILL.md", "caveman\n")
    put(home / ".agents/skills/tdd/SKILL.md", "an older tdd\n")
    put(home / ".agents/skills/paseo-help/SKILL.md", "paseo\n")
    put(home / ".claude/settings.json", "{}")
    put(home / ".claude/skills/mine/SKILL.md", "my own\n")
    for args in (["init", "-q"], ["add", "."], ["-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "x"]):
        subprocess.run(["git", *args], cwd=repo, check=True)
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setattr(uc, "REPO", repo)
    return repo, home


def tree(root):
    return {str(p.relative_to(root)): p.read_bytes() for p in root.rglob("*") if p.is_file()}


def test_update_installs_claude_versions_and_leaves_everything_else(env, capsys):
    repo, home = env
    agents = tree(home / ".agents")
    assert uc.main([]) == 0
    claude = home / ".claude"
    assert sorted(d.name for d in (claude / "skills").iterdir()) == ["caveman", "mine", "start", "tdd"]
    assert (claude / "skills/start/SKILL.md").read_text() == "claude start\n"
    assert (claude / "skills/tdd/SKILL.md").read_text() == (
        "see ~/.claude/skills/start/SKILL.md, ~/.claude/skills/start/references/a.md. ~/.claude/skills/tdd\n")
    assert (claude / "skills/start/scripts/run.sh").stat().st_mode & 0o100
    assert not (claude / "skills/start/scripts/look.js").exists()
    assert (claude / "agents/scout.md").read_text() == "scout\n"
    assert (claude / "CLAUDE.md").read_text() == "rules\n"
    assert (claude / "settings.json").read_text() == "{}"
    assert tree(home / ".agents") == agents
    capsys.readouterr()
    assert uc.main([]) == 0
    assert "0 files written, 0 removed" in capsys.readouterr().out


def test_a_source_that_moved_on_stops_the_update_until_accepted(env, capsys):
    repo, home = env
    uc.main([])
    put(repo / "skills/start/SKILL.md", "omp start\na new rule\n")
    put(repo / "skills/tdd/SKILL.md", "new tdd\n")
    before = tree(home)
    capsys.readouterr()
    assert uc.main([]) == 1
    out = capsys.readouterr().out
    assert "+a new rule" in out and "--accept start/SKILL.md" in out
    assert tree(home) == before
    put(repo / "claude/skills/start/SKILL.md", "claude start\na new rule\n")
    assert uc.main(["--accept", "start/SKILL.md"]) == 0
    assert uc.main([]) == 0
    assert (home / ".claude/skills/start/SKILL.md").read_text() == "claude start\na new rule\n"


def test_an_edit_in_claude_is_never_overwritten(env, capsys):
    repo, home = env
    uc.main([])
    live = home / ".claude/CLAUDE.md"
    live.write_text("rules\nmy edit\n")
    put(repo / "claude/CLAUDE.md", "other rules\n")
    put(repo / "skills/tdd/SKILL.md", "new tdd\n")
    before = tree(home)
    assert uc.main([]) == 1
    assert "~/.claude/CLAUDE.md" in capsys.readouterr().out
    assert tree(home) == before
    put(repo / "claude/CLAUDE.md", "rules\nmy edit\n")  # the edit is saved in the repo
    assert uc.main([]) == 0


def test_a_retired_skill_goes_and_check_changes_nothing(env):
    repo, home = env
    uc.main([])
    (repo / "skills/tdd/SKILL.md").unlink()
    (home / ".agents/skills/tdd/SKILL.md").unlink()
    before = tree(home)
    assert uc.main(["--check"]) == 0
    assert tree(home) == before
    assert uc.main([]) == 0
    assert not (home / ".claude/skills/tdd").exists()
    assert (home / ".claude/skills/mine/SKILL.md").exists()


def test_a_link_into_the_omp_skills_is_replaced_not_written_through(env):
    repo, home = env
    (home / ".claude/skills/start").symlink_to(home / ".agents/skills/caveman")
    agents = tree(home / ".agents")
    assert uc.main([]) == 0
    assert not (home / ".claude/skills/start").is_symlink()
    assert tree(home / ".agents") == agents


def test_a_claude_version_without_a_source_stops_the_update(env, capsys):
    repo, home = env
    (repo / "skills/start/SKILL.md").rename(repo / "skills/start/OLD.md")
    put(repo / "skills/start/SKILL.md", "omp start\n")
    put(repo / "claude/skills/start/references/gone.md", "x\n")
    assert uc.main([]) == 1
    assert "delete the Claude version" in capsys.readouterr().out


def test_every_claude_version_in_this_repo_matches_its_source():
    repo = Path(__file__).resolve().parents[2]
    written_for = json.loads((repo / "claude/versions.json").read_text())
    versions = {str(p.relative_to(repo / "claude/skills")) for p in uc.files(repo / "claude/skills")}
    assert versions == written_for.keys()
    assert [r for r in versions if uc.blob_id((repo / "skills" / r).read_bytes()) != written_for[r]] == []
