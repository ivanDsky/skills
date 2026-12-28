#!/usr/bin/env python3
"""Update Claude Code (~/.claude) from this checkout. Run it after `git pull`.

Usage:
    scripts/update_claude.py                     # update; writes only files that changed
    scripts/update_claude.py --check             # show what an update would do, change nothing
    scripts/update_claude.py --accept <file>...  # the Claude version of <skill>/<path> is up to date again

What goes in:
- every skill of this repo, and every other skill in ~/.agents/skills (only read; scripts/update.sh
  refreshes them), except OMP_ONLY and paseo*. In .md files skill:// links and ~/.agents/skills
  paths become ~/.claude/skills paths.
- claude/skills/<skill>/<path>: the Claude version of a file that omp and Claude Code need worded
  differently; it replaces the file from skills/.
- claude/agents/*.md and claude/CLAUDE.md.
Settings, hooks, memories and skills that did not come from here are never touched.

It stops before writing anything when
- a file in skills/ changed after its Claude version was written (claude/versions.json holds the
  git blob id it was written against): bring the change over, then --accept it;
- an installed file was edited in ~/.claude: move the edit into this repo, or delete that file.
"""
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
OMP_ONLY = {"adopt-tool", "ask-agent", "integrate-skill", "orca-cli", "orchestration", "skill-doctor"}
OMP_ONLY_FILES = {"start/scripts/look.js"}
JUNK = {"__pycache__", ".pytest_cache", ".DS_Store"}
SKILL_LINK = re.compile(r"skill://([a-z0-9-]+)((?:/[\w.-]+)*)")
# Words that mean something only in omp or Paseo; reported for new and changed files.
OMP_WORDS = re.compile(r"\bomp\b|\bPaseo\b|\b(?:local|agent|history|proc)://|send_agent_prompt|create_agent")


def blob_id(data):
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def files(root):
    return (p for p in sorted(root.rglob("*")) if p.is_file() and not JUNK & set(p.relative_to(root).parts))


def for_claude(text):
    text = SKILL_LINK.sub(lambda m: "~/.claude/skills/" + m[1] + (m[2] or "/SKILL.md"), text)
    return text.replace("~/.agents/skills", "~/.claude/skills")


def skill_dirs(repo, agents_skills):
    if not agents_skills.is_dir():
        sys.exit(f"{agents_skills} is missing: the skills from other repos come from there. Run scripts/update.sh first.")
    dirs = {d.name: d for d in agents_skills.iterdir() if (d / "SKILL.md").is_file()}
    dirs.update({d.name: d for d in (repo / "skills").iterdir() if (d / "SKILL.md").is_file()})
    return {n: d for n, d in sorted(dirs.items()) if n not in OMP_ONLY and not n.startswith("paseo")}


def build(repo, agents_skills):
    """({path under ~/.claude: (bytes, mode)}, [Claude versions older than their source])."""
    out, stale = {}, []
    ours = repo / "claude"
    written_for = json.loads((ours / "versions.json").read_text())
    versions = {str(p.relative_to(ours / "skills")): p for p in files(ours / "skills")}
    for name, d in skill_dirs(repo, agents_skills).items():
        for p in files(d):
            rel = f"{name}/{p.relative_to(d)}"
            if rel in OMP_ONLY_FILES:
                continue
            data = p.read_bytes()
            version = versions.pop(rel, None)
            if version:
                if written_for.get(rel) != blob_id(data):
                    stale.append(rel)
                data = version.read_bytes()
            elif p.suffix == ".md":
                data = for_claude(data.decode()).encode()
            out[f"skills/{rel}"] = (data, 0o755 if p.stat().st_mode & 0o100 else 0o644)
    stale += versions  # the source file is gone
    for p in files(ours / "agents"):
        out[f"agents/{p.name}"] = (p.read_bytes(), 0o644)
    out["CLAUDE.md"] = ((ours / "CLAUDE.md").read_bytes(), 0o644)
    return out, stale


def skill_link(claude, rel):
    """The symlink standing where the skill's own directory belongs, else None."""
    parts = Path(rel).parts
    d = claude / parts[0] / parts[1] if parts[0] == "skills" else None
    return d if d and d.is_symlink() else None


def plan(claude, new, installed):
    """(write, remove, edited): paths under ~/.claude."""
    write, remove, edited = [], [], []
    for rel in sorted(new.keys() | installed.keys()):
        live = claude / rel
        have = None
        if live.is_file() and not skill_link(claude, rel):
            have = blob_id(live.read_bytes())
        want = blob_id(new[rel][0]) if rel in new else None
        if have == want:
            if want and (live.stat().st_mode ^ new[rel][1]) & 0o100:
                write.append(rel)
        elif have and have != installed.get(rel):
            edited.append(rel)
        elif want:
            write.append(rel)
        else:
            remove.append(rel)
    return write, remove, edited


def apply(claude, new, write, remove):
    for rel in write:
        link = skill_link(claude, rel)
        if link:
            link.unlink()
        dest = claude / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        tmp = dest.with_name(dest.name + ".new")
        tmp.write_bytes(new[rel][0])
        tmp.chmod(new[rel][1])
        os.replace(tmp, dest)  # a running session never reads half a file
    for rel in remove:
        dest = claude / rel
        dest.unlink()
        for d in dest.parents:
            if d in (claude, claude / "skills") or any(d.iterdir()):
                break
            d.rmdir()


def accept(repo, names):
    path = repo / "claude" / "versions.json"
    versions = json.loads(path.read_text())
    for rel in names:
        source, version = repo / "skills" / rel, repo / "claude" / "skills" / rel
        if source.is_file() and version.is_file():
            versions[rel] = blob_id(source.read_bytes())
        elif not version.exists():
            versions.pop(rel, None)
        else:
            sys.exit(f"skills/{rel} is gone: delete claude/skills/{rel}, then --accept it again")
    path.write_text(json.dumps(versions, indent=2, sort_keys=True) + "\n")


def explain_stale(repo, stale):
    versions = json.loads((repo / "claude" / "versions.json").read_text())
    print("Nothing written. These files changed after their Claude version was written:")
    for rel in stale:
        print(f"\n  skills/{rel}   ->   claude/skills/{rel}")
        source = repo / "skills" / rel
        if not source.is_file():
            print("  the source is gone: delete the Claude version too")
        elif rel in versions:
            r = subprocess.run(["git", "diff", "--no-ext-diff", versions[rel], "--", str(source)],
                               cwd=repo, capture_output=True, text=True)
            if r.returncode or not r.stdout:
                old = subprocess.run(["git", "cat-file", "blob", versions[rel]], cwd=repo, capture_output=True)
                r = subprocess.run(["diff", "-u", "-", str(source)], input=old.stdout.decode(),
                                   capture_output=True, text=True) if old.returncode == 0 else None
            print(r.stdout if r else "  (the old text is not in git)")
    print("\nBring the change into the Claude version, then:\n  scripts/update_claude.py --accept " + " ".join(stale))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--check", action="store_true", help="show what an update would do, change nothing")
    ap.add_argument("--accept", nargs="+", metavar="FILE", help="<skill>/<path> whose Claude version is up to date again")
    a = ap.parse_args(argv)
    if a.accept:
        accept(REPO, a.accept)
        return 0
    claude = Path.home() / ".claude"
    state = claude / ".ivandsky-skills.json"
    new, stale = build(REPO, Path.home() / ".agents" / "skills")
    if stale:
        explain_stale(REPO, stale)
        return 1
    installed = json.loads(state.read_text()) if state.exists() else {}
    write, remove, edited = plan(claude, new, installed)
    if edited:
        print("Nothing written. These files were edited in ~/.claude and the edit is not in this repo:")
        for rel in edited:
            print(f"  ~/.claude/{rel}")
        print("Move the edit into this repo (claude/ or skills/), or delete the file, and run this again.")
        return 1
    if not a.check:
        apply(claude, new, write, remove)
        state.write_text(json.dumps({rel: blob_id(data) for rel, (data, _) in new.items()}, indent=1) + "\n")
    for rel in write:
        print(("would write " if a.check else "wrote ") + rel)
    for rel in remove:
        print(("would remove " if a.check else "removed ") + rel)
    wording = [rel for rel in write if rel.startswith("skills/") and rel.endswith(".md")
               and not (REPO / "claude" / rel).exists() and OMP_WORDS.search(new[rel][0].decode())]
    if wording:
        print("Uses omp or Paseo words; needs a Claude version if they are instructions:")
        for rel in wording:
            print(f"  {rel}")
    count = len({rel.split("/")[1] for rel in new if rel.startswith("skills/")})
    print(f"{count} skills; {len(write)} files {'to write' if a.check else 'written'}, {len(remove)} "
          f"{'to remove' if a.check else 'removed'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
