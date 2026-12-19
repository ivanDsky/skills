"""ship_apk.py nested Gradle modules and the --adb route (only the PROFILE.local.md `- adb:` device).

Run: python3 -m pytest skills/deliver/scripts/tests
"""
import os
import subprocess
import sys
from types import SimpleNamespace

import pytest

import ship_apk
from conftest import SCRIPTS

IDENT = {"VERSION_CODE": "1201", "VERSION_NAME": "0.1.0-todo-row.1", "APK_NAME": "x.apk", "SLUG": "todo-row"}


def fake_gradlew(root):
    g = root / "gradlew"
    g.write_text('#!/bin/sh\necho "$@" > gradlew-args.txt\n')
    g.chmod(0o755)


@pytest.mark.parametrize("module", ["gallery:android", ":gallery:android"])
def test_nested_module_builds_and_finds_its_apk(repo, module):
    fake_gradlew(repo)
    out = repo / "gallery" / "android" / "build" / "outputs" / "apk" / "debug"
    out.mkdir(parents=True)
    (out / "android-debug.apk").write_bytes(b"apk")
    scratch = repo / ".scratch" / "todo-row"
    scratch.mkdir(parents=True)
    a = SimpleNamespace(root=repo, module=module, variant="debug")
    assert ship_apk.build(a, IDENT, scratch) == out / "android-debug.apk"
    assert (repo / "gradlew-args.txt").read_text().split()[0] == ":gallery:android:assembleDebug"


def test_flat_module_unchanged(repo):
    fake_gradlew(repo)
    out = repo / "app" / "build" / "outputs" / "apk" / "release"
    out.mkdir(parents=True)
    (out / "app-release.apk").write_bytes(b"apk")
    scratch = repo / ".scratch" / "s"
    scratch.mkdir(parents=True)
    a = SimpleNamespace(root=repo, module="app", variant="release")
    assert ship_apk.build(a, IDENT, scratch) == out / "app-release.apk"
    assert (repo / "gradlew-args.txt").read_text().split()[0] == ":app:assembleRelease"


@pytest.fixture
def adb_models(adb, monkeypatch):
    """adb_models(*models): one attached device per model (emulator-5554, 5556, ...)."""
    def attach(*models):
        adb(*([0] * len(models)))
        monkeypatch.setenv("ADB_FAKE_MODELS", ",".join(models))
    return attach


def local(repo, text):
    (repo / "PROFILE.local.md").write_text(text)


def test_wrong_device_attached_is_refused_and_points_to_taildrop(repo, adb_models):
    """The real miss: only a Pixel on wireless adb while the PROFILE device is the tablet."""
    local(repo, "- device: tab-s9 @ tab\n- adb: SM_X910\n")
    adb_models("Pixel_8_Pro")
    with pytest.raises(SystemExit) as e:
        ship_apk.adb_target(repo)
    assert "Pixel_8_Pro" in str(e.value) and "Taildrop" in str(e.value)


def test_model_match_picks_that_device_among_others(repo, adb_models):
    local(repo, "- adb: SM_X910\n")
    adb_models("Pixel_8_Pro", "SM_X910")
    assert ship_apk.adb_target(repo) == "emulator-5556"


def test_serial_match(repo, adb_models):
    local(repo, "- tailscale: host\n  - adb: emulator-5554\n")
    adb_models("SM_X910", "SM_X910")
    assert ship_apk.adb_target(repo) == "emulator-5554"


def test_ambiguous_model_asks_for_the_serial(repo, adb_models):
    local(repo, "- adb: SM_X910\n")
    adb_models("SM_X910", "SM_X910")
    with pytest.raises(SystemExit) as e:
        ship_apk.adb_target(repo)
    assert "serial" in str(e.value)


def test_no_adb_line_means_no_adb_route(repo, adb_models):
    local(repo, "- device: tab-s9\n- adb: <serial-or-model>\n")
    adb_models("SM_X910")
    with pytest.raises(SystemExit) as e:
        ship_apk.adb_target(repo)
    assert "- adb:" in str(e.value)


def test_install_goes_to_the_matched_serial(repo, adb_models, monkeypatch, tmp_path):
    log = tmp_path / "adb-installs.log"
    monkeypatch.setenv("ADB_FAKE_LOG", str(log))
    adb_models("Pixel_8_Pro", "SM_X910")
    apk = tmp_path / "ALife-0.1.0-1201-debug.apk"
    apk.write_bytes(b"apk")
    assert ship_apk.adb_install(apk, "emulator-5556") == "adb:emulator-5556"
    assert log.read_text() == f"emulator-5556 {apk}\n"


def test_cli_adb_mismatch_fails_before_allocating(repo, adb_models):
    local(repo, "- adb: SM_X910\n")
    adb_models("Pixel_8_Pro")
    r = subprocess.run([sys.executable, str(SCRIPTS / "ship_apk.py"), "--adb"], cwd=repo, env=os.environ.copy(),
                       capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=30)
    assert r.returncode != 0 and "Pixel_8_Pro" in r.stderr
    assert not (repo / ".scratch").exists()  # no versionCode burned
