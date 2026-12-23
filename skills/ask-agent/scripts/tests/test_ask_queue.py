"""ask_queue.py against a real git repo and a fake `paseo` that records what is sent to whom."""
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "ask_queue.py"
FAKE_PASEO = """#!{python}
import json, os, sys
from pathlib import Path
root = Path(os.environ["FAKE_PASEO"])
args = sys.argv[1:]
gone = (root / "gone").read_text().split() if (root / "gone").exists() else []
if args[:2] == ["agent", "inspect"]:
    print(json.dumps({{"Name": "name-of-" + args[2], "Archived": args[2] in gone, "Cwd": os.environ["FAKE_CWD"]}}))
elif args[0] == "send":
    with open(root / "sent", "a") as f:
        f.write(json.dumps({{"to": args[1], "text": args[args.index("--prompt") + 1]}}) + "\\n")
elif args[:2] == ["workspace", "create"]:
    (root / "ws").mkdir(exist_ok=True)
    print(json.dumps({{"workspaceId": "wks_1", "cwd": str(root / "ws")}}))
elif args[0] == "run":
    assert "PASEO_AGENT_ID" not in os.environ
    print(json.dumps({{"agentId": "desk"}}))
"""


class Project:
    def __init__(self, tmp_path):
        self.root = tmp_path / "paseo"
        self.root.mkdir()
        cli = self.root / "cli"
        cli.write_text(FAKE_PASEO.format(python=sys.executable))
        cli.chmod(0o755)
        self.repo = tmp_path / "repo"
        self.repo.mkdir()
        self.env = {**os.environ, "GIT_CONFIG_GLOBAL": os.devnull, "PASEO_CLI": str(cli), "FAKE_PASEO": str(self.root),
                    "FAKE_CWD": str(self.repo)}
        subprocess.run(["git", "init", "-q"], cwd=self.repo, env=self.env, check=True)

    def run(self, who, *args, stdin="", code=0, cwd=None):
        stdin = stdin if isinstance(stdin, str) else json.dumps(stdin)
        p = subprocess.run([sys.executable, str(SCRIPT), *args], cwd=cwd or self.repo, input=stdin, text=True,
                           capture_output=True, env={**self.env, "PASEO_AGENT_ID": who})
        assert p.returncode == code, f"{args} -> {p.returncode}\n{p.stdout}\n{p.stderr}"
        return p.stdout + p.stderr

    def sent(self, to):
        log = self.root / "sent"
        lines = [json.loads(x) for x in log.read_text().splitlines()] if log.exists() else []
        return [x["text"] for x in lines if x["to"] == to]

    def archive(self, *agents):
        (self.root / "gone").write_text(" ".join(agents))

    @property
    def registration(self):
        return self.repo / ".git" / "ask-queue" / "agent.json"


@pytest.fixture
def project(tmp_path):
    p = Project(tmp_path)
    p.run("boss", "start", "--provider", "omp/x")
    return p


def test_answer_reaches_the_asker_word_for_word(project):
    assert project.run("owner", "add", stdin={"title": "Which export format?", "options": ["CSV", "JSON"]}).strip() == "q1"
    assert "added q1" in project.sent("desk")[0]
    assert "Which export format?" in project.run("desk", "next")
    project.run("desk", "asking", "q1")
    project.run("desk", "answer", "q1", stdin='CSV, but "quoted"\nand $HOME stays')
    assert project.sent("owner")[0].endswith('CSV, but "quoted"\nand $HOME stays')
    assert project.run("desk", "next").strip() == "nothing"
    assert "user said" in project.run("owner", "list", "--mine")


def test_an_agent_whose_shell_moved_elsewhere_still_uses_its_projects_queue(project, tmp_path):
    project.run("owner", "add", stdin={"title": "One"}, cwd=tmp_path)
    assert "One" in project.run("desk", "next")


def test_next_puts_the_most_urgent_first(project):
    project.run("a", "add", stdin=[{"title": "Later one", "urgency": "later"}, {"title": "Soon one"},
                                   {"title": "Now one", "urgency": "now"}])
    out = project.run("desk", "next")
    assert out.index("Now one") < out.index("Soon one") < out.index("Later one")


def test_question_changed_on_screen_is_not_answered_with_the_old_answer(project):
    project.run("owner", "add", stdin={"title": "Delete the old table?", "approval": True})
    project.run("desk", "asking", "q1")
    project.run("owner", "update", "q1", stdin={"title": "Delete both old tables?"})
    project.run("desk", "answer", "q1", stdin="yes", code=3)
    assert project.sent("owner") == []
    again = project.run("desk", "next")
    assert "Delete both old tables?" in again and "yes" in again
    project.run("desk", "asking", "q1")
    project.run("desk", "answer", "q1", stdin="no")
    assert project.sent("owner")[0].endswith("no")


def test_withdrawn_question_leaves_the_queue_and_a_late_answer_says_so(project):
    project.run("owner", "add", stdin=[{"title": "One"}, {"title": "Two"}])
    project.run("desk", "asking", "q1")
    project.run("owner", "withdraw", "q1", "--why", "solved")
    project.run("owner", "withdraw", "q2", "--why", "solved")
    assert project.run("desk", "next").strip() == "nothing"
    project.run("desk", "asking", "q2", code=1)
    project.run("desk", "answer", "q1", stdin="blue")
    assert "you withdrew it" in project.sent("owner")[0]


def test_withdrawing_someone_elses_question_tells_them(project):
    project.run("owner", "add", stdin={"title": "One"})
    project.run("boss", "withdraw", "q1", "--why", "the plan changed")
    assert "the plan changed" in project.sent("owner")[0]


def test_question_back_returns_to_the_asker_until_updated(project):
    project.run("owner", "add", stdin={"title": "Room or files?"})
    project.run("desk", "asking", "q1")
    project.run("desk", "answer", "q1", "--question-back", stdin="what is Room?")
    assert "asks back" in project.sent("owner")[0]
    assert project.run("desk", "next").strip() == "nothing"
    project.run("owner", "update", "q1", stdin={"context": "Room is Android's database library."})
    assert "Android's database" in project.run("desk", "next")


def test_only_the_ask_agent_records_answers(project):
    project.run("owner", "add", stdin={"title": "Release 1.2?", "approval": True})
    project.run("owner", "asking", "q1", code=1)
    project.run("owner", "answer", "q1", stdin="yes", code=1)
    project.run("desk", "answer", "q1", stdin="yes", code=1)
    project.run("desk", "asking", "q1")
    project.run("desk", "answer", "q1", stdin="  \n", code=1)


def test_notes_need_no_answer(project):
    project.run("boss", "add", stdin={"kind": "note", "title": "Night summary", "context": "3 fixes landed",
                                      "links": ["http://x/doc"]})
    out = project.run("desk", "next")
    assert "3 fixes landed" in out and "http://x/doc" in out
    project.run("desk", "seen", "q1")
    assert project.run("desk", "next").strip() == "nothing"


@pytest.mark.parametrize("bad", [
    {"title": ""}, {"title": "x", "urgency": "asap"}, {"title": "x", "option": ["a"]}, {"title": "x", "options": "a"},
    {"title": "x", "options": ["a"], "recommended": "b"}, {"kind": "note", "title": "x"},
    {"title": "x", "options": ["yes"], "recommended": "yes", "approval": True},
])
def test_bad_items_are_refused_and_nothing_is_saved(project, bad):
    project.run("a", "add", stdin=[{"title": "good"}, bad], code=1)
    assert project.run("desk", "next").strip() == "nothing"


def test_parallel_adds_all_survive(project):
    with ThreadPoolExecutor(12) as pool:
        ids = list(pool.map(lambda n: project.run(f"a{n}", "add", stdin={"title": f"t{n}"}).strip(), range(12)))
    assert len(set(ids)) == 12
    assert project.run("desk", "next").count("## q") == 12


def test_answer_for_a_gone_asker_goes_to_whoever_started_the_ask_agent(project):
    project.run("owner", "add", stdin=[{"title": "One"}, {"title": "Two"}])
    project.run("desk", "asking", "q1", "q2")
    project.archive("owner")
    project.run("desk", "answer", "q1", stdin="blue")
    assert "agent that asked is gone" in project.sent("boss")[0]
    project.archive("owner", "boss")
    project.run("desk", "answer", "q2", stdin="red", code=4)
    assert "NOT DELIVERED" in project.run("desk", "list")


def test_archived_ask_agent_frees_the_ask_tool_and_keeps_the_question(project):
    project.archive("desk")
    assert "no live ask agent" in project.run("owner", "add", stdin={"title": "One"}, code=4)
    assert not project.registration.exists()
    project.archive()
    project.run("boss", "start", "--provider", "omp/x")
    assert "One" in project.run("desk", "next")


def test_start_twice_keeps_one_agent_and_stop_unregisters(project):
    assert "already running" in project.run("owner", "start", "--provider", "omp/x")
    assert json.loads(project.registration.read_text())["started_by"] == "boss"
    assert "interruptMode: wait" in (project.root / "ws/.omp/config.yml").read_text()
    project.run("boss", "stop")
    assert not project.registration.exists()


def test_config_keeps_the_projects_other_settings(tmp_path, monkeypatch):
    monkeypatch.syspath_prepend(str(SCRIPT.parent))
    from ask_queue import write_config
    (tmp_path / ".omp").mkdir()
    config = tmp_path / ".omp/config.yml"
    config.write_text("theme: dark\nask:\n  timeout: 30\ninterruptMode: immediate\nbash:\n  a: 1\n")
    write_config(tmp_path)
    assert config.read_text() == "theme: dark\nbash:\n  a: 1\ninterruptMode: wait\nask:\n  timeout: 0\n"
