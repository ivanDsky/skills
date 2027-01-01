"""ship_apk.py routes: the user's own store first, Taildrop when there is none or when asked.

Run: python3 -m pytest skills/deliver/scripts/tests
"""
import subprocess
import sys

import pytest

import ship_apk

IDENT = {"VERSION_CODE": "1201", "VERSION_NAME": "0.1.0-todo-row.1", "APK_NAME": "x.apk", "SLUG": "todo-row"}


@pytest.fixture
def store(tmp_path, monkeypatch):
    """A fake `app-updates` that writes its arguments down; returns (log, set_exit_code)."""
    log, cmd = tmp_path / "store.log", tmp_path / "app-updates"

    def answer(code):
        cmd.write_text(f'#!/bin/sh\nprintf "%s\\n" "$@" > "{log}"\n[ {code} = 0 ] || echo "no server" >&2\nexit {code}\n')
        cmd.chmod(0o755)

    answer(0)
    monkeypatch.setenv("APP_UPDATES_CMD", str(cmd))
    return log, answer


@pytest.fixture
def ship(repo, tmp_path, monkeypatch, capsys):
    """ship(*args): main() with the build faked; returns the printed DEVICE and the Taildrop targets used."""
    built, sent = tmp_path / "built.apk", []
    built.write_bytes(b"apk")
    monkeypatch.chdir(repo)
    monkeypatch.setattr(ship_apk, "allocate", lambda a: IDENT)
    monkeypatch.setattr(ship_apk, "build", lambda a, i, s: built)
    monkeypatch.setattr(ship_apk, "badging", lambda r, apk: {})
    monkeypatch.setattr(ship_apk, "verify", lambda *a: None)
    monkeypatch.setattr(ship_apk, "tailscale_ready", lambda: None)
    monkeypatch.setattr(ship_apk, "send", lambda apk, targets: sent.append(targets) or targets[0])

    def run(*args):
        monkeypatch.setattr(sys, "argv", ["ship_apk.py", *args])
        ship_apk.main()
        out = dict(line.split("=", 1) for line in capsys.readouterr().out.splitlines())
        return out["DEVICE"], sent

    return run


def test_store_is_the_default_and_needs_no_device(ship, store, repo):
    assert ship() == ("updates", [])
    assert store[0].read_text().splitlines() == [
        "add", str(repo / ".scratch/todo-row/x.apk"), "--news=init", "--from=feature/sync-engine"]
    assert "device=updates" in (repo / ".scratch/todo-row/ledger.md").read_text()


def test_news_replaces_the_commit_subject(ship, store):
    ship("--news", "-Two lists, side by side")
    assert "--news=-Two lists, side by side" in store[0].read_text()


@pytest.mark.parametrize("args", [("--taildrop",), ("--device", "tab")])
def test_taildrop_when_asked(ship, store, repo, args):
    (repo / "PROFILE.local.md").write_text("- device: tab\n")
    assert ship(*args) == ("tab", [["tab"]])
    assert not store[0].exists()


def test_build_only_does_not_reach_the_store(ship, store):
    assert ship("--build-only") == ("build-only", [])
    assert not store[0].exists()


def test_taildrop_on_a_machine_without_a_store(ship, repo, monkeypatch):
    monkeypatch.setenv("APP_UPDATES_CMD", "")
    (repo / "PROFILE.local.md").write_text("- device: tab\n")
    assert ship() == ("tab", [["tab"]])


def test_a_refusal_is_not_a_delivery(ship, store, repo):
    store[1](3)
    with pytest.raises(SystemExit) as e:
        ship()
    assert "not delivered" in str(e.value)
    assert not (repo / ".scratch/todo-row/ledger.md").exists()
