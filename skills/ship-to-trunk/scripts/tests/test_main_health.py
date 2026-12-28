"""main_health.py against the real PuzzleBox PROFILE wording and real `gh` JSON.

Regression: #26 — `unknown` reported because most recent runs were cancelled.
Run: python3 -m pytest skills/ship-to-trunk/scripts/tests
"""
import argparse
import fcntl
import json
import os
import select
import subprocess
import sys
import threading
import time

import pytest

import main_health
from conftest import FIXTURES, SCRIPTS, git, init_repo

SCRIPT = SCRIPTS / "main_health.py"
SUPERSEDED = "cancelled"


@pytest.fixture
def repo(tmp_path, profile_text):
    return init_repo(tmp_path / "repo", {"PROFILE.md": profile_text})


def mh(repo, *args):
    r = subprocess.run([sys.executable, str(SCRIPT), *args], cwd=repo, capture_output=True, text=True, timeout=30)
    return r.returncode, r.stdout.strip(), r.stderr.strip()


def test_workflow_comes_from_release_basename_of_real_profile(repo, gh, real_runs):
    gh.set(runs=real_runs)
    assert mh(repo, "status")[0] == 0
    run_list = [c for c in gh.calls() if c[:2] == ["run", "list"]]
    assert run_list and all(c[c.index("--workflow") + 1] == "release.yml" for c in run_list)
    assert all(c[c.index("--branch") + 1] == "main" for c in run_list)


def test_real_runs_green_at_newest_success(repo, gh, real_runs):
    gh.set(runs=real_runs)
    rc, out, _ = mh(repo, "status")
    assert (rc, out) == (0, "green at 889eafb35 (run 43640083876)")


def test_most_recent_runs_cancelled_is_not_unknown(repo, gh, real_runs):
    """#26: 28 of 30 runs cancelled (newest 28 here, re-labelled from real rows)."""
    runs = [dict(r, conclusion=SUPERSEDED) for r in real_runs[:28]] + real_runs[28:]
    assert [r["conclusion"] for r in runs].count(SUPERSEDED) >= 28
    gh.set(runs=runs)
    rc, out, _ = mh(repo, "status")
    assert rc == 0
    assert out.startswith("green at ") and out != "unknown"
    assert out == "green at " + runs[28]["headSha"][:9] + " (run 43619431758)"  # newest real success below the cancelled block


def test_cancelled_runs_do_not_hide_a_real_failure(repo, gh, real_runs):
    """Real window: three cancelled runs newer than the one real failure."""
    window = real_runs[4:]  # cancelled x3, failure, then successes
    assert [r["conclusion"] for r in window[:4]] == ["cancelled"] * 3 + ["failure"]
    gh.set(runs=window)
    rc, out, _ = mh(repo, "status")
    lines = out.splitlines()
    assert rc == 3 and lines[0] == "red"
    assert "run 43636165873" in lines[1]
    assert lines[2].startswith("claim: none")
    assert lines[3] == "held: none"


def test_only_cancelled_runs_is_unknown_not_red(repo, gh, real_runs):
    gh.set(runs=[dict(r, conclusion=SUPERSEDED) for r in real_runs[:7]])
    rc, out, _ = mh(repo, "status")
    assert (rc, out) == (0, "unknown")


def test_ledger_lives_in_git_common_dir_not_the_tree(repo, gh, real_runs):
    gh.set(runs=real_runs)
    mh(repo, "status")
    assert (repo / ".git" / "agent-builds" / "main-health.jsonl").is_file()
    assert not (repo / "agent-builds").exists()


def test_claim_hold_and_takeover_rules(repo, gh, real_runs, real_prs):
    gh.set(runs=real_runs[4:], prs=real_prs)
    assert mh(repo, "status")[0] == 3
    rc, out, _ = mh(repo, "claim", "--who", "orch-a", "--culprit", "43636165873", "--fix-pr", "971")
    assert rc == 0 and "orch-a culprit 43636165873, fix PR #971" in out
    rc, _, err = mh(repo, "claim", "--who", "orch-b", "--culprit", "x")
    assert rc == 1 and "claimed" in err
    assert mh(repo, "hold", "--pr", "970", "--who", "orch-b")[0] == 0
    assert mh(repo, "hold", "--pr", "971", "--who", "orch-b")[0] == 0
    # `held` lists only PRs still open: 970 is the real merged PR, 971 the real open one.
    rc, out, _ = mh(repo, "held")
    assert rc == 0 and "#971 held by orch-b" in out and "#970" not in out


def test_claim_refused_when_main_not_red(repo, gh, real_runs):
    gh.set(runs=real_runs)
    rc, _, err = mh(repo, "claim", "--who", "a", "--culprit", "x")
    assert rc == 1 and "nothing to claim" in err


def test_no_workflow_configured_is_a_usage_error(tmp_path, gh):
    repo = init_repo(tmp_path / "bare", {"README.md": "x"})
    rc, _, err = mh(repo, "status")
    assert rc != 0 and "no workflow" in err


# Red-run failure details. Fixtures are trimmed real `gh run view --log-failed`
# output of PuzzleBox `Main` reds: a flaky test (run 43636165873), a Robolectric
# android-all download (run 44212142333), and a run whose job never started
# (run 43098688199, its real `--json jobs`).
RED_RUN = "43636165873"  # the real failure in real_runs[4:]
FLAKY = "HintSearchTest.invalidate after compute finished but before deliver ran delivers nothing"


def fixture_text(name):
    return (FIXTURES / name).read_text()


def red_records(repo):
    path = repo / ".git" / "agent-builds" / "main-health.jsonl"
    return [r for r in map(json.loads, path.read_text().splitlines()) if r.get("conclusion") == "failure"]


def test_flaky_test_red_records_the_test_and_names_it(repo, gh, real_runs):
    gh.set(runs=real_runs[4:], logs={RED_RUN: fixture_text("gh_run_log_failed_flaky_test.txt")})
    rc, out, _ = mh(repo, "status")
    assert rc == 3
    [rec] = red_records(repo)
    assert (rec["failed_tests"], rec["cause_hint"]) == ([FLAKY], "test")
    assert out.splitlines()[1].endswith(f"; cause test: {FLAKY}")


def test_robolectric_download_red_caps_names_at_50(repo, gh, real_runs):
    gh.set(runs=real_runs[4:], logs={RED_RUN: fixture_text("gh_run_log_failed_robolectric_download.txt")})
    rc, out, _ = mh(repo, "status")
    assert rc == 3
    [rec] = red_records(repo)
    assert rec["cause_hint"] == "download"
    assert len(rec["failed_tests"]) == 50 and len(set(rec["failed_tests"])) == 50  # 148 distinct in the log
    assert rec["failed_tests"][:3] == ["FlatPressTintTest.classMethod", "HomeDoorsTest.classMethod",
                                       "HomeRecentEmptyTabletTest.classMethod"]
    assert out.splitlines()[1].endswith(
        "; cause download: FlatPressTintTest.classMethod, HomeDoorsTest.classMethod, "
        "HomeRecentEmptyTabletTest.classMethod, +47+ more")


@pytest.fixture
def infra_red(gh, real_runs):
    """The newest run failed and none of its jobs ever started (Actions off, billing)."""
    jobs = json.loads(fixture_text("gh_run_view_jobs_never_started.json"))["jobs"]
    gh.set(runs=real_runs[4:], logs={RED_RUN: ""}, jobs={RED_RUN: jobs})


def test_job_that_never_started_is_infra_and_reads_unknown_not_red(repo, infra_red):
    rc, out, _ = mh(repo, "status")
    [rec] = red_records(repo)
    assert (rec["failed_tests"], rec["cause_hint"]) == ([], "infra")
    assert (rc, out.splitlines()) == (0, ["unknown", f"unknown: last run {RED_RUN} infra (no job started)"])


def test_infra_only_red_pauses_nothing_and_takes_no_claim(repo, infra_red):
    rc, out, _ = mh(repo, "watch", "--who", "t")
    assert (rc, out.splitlines()) == (0, [f"unknown: last run {RED_RUN} infra (no job started)",
                                          "main unknown; nothing pending"])
    rc, _, err = mh(repo, "claim", "--who", "a", "--culprit", "x")
    assert rc == 1 and "main is unknown; nothing to claim" in err


def test_infra_hint_with_failed_tests_stays_red(repo, gh, real_runs):
    log = "FooTest > bar FAILED\nThe runner has received a shutdown signal.\n"
    gh.set(runs=real_runs[4:], logs={RED_RUN: log})
    rc, out, _ = mh(repo, "status")
    [rec] = red_records(repo)
    assert (rec["failed_tests"], rec["cause_hint"]) == (["FooTest.bar"], "infra")
    assert rc == 3 and out.splitlines()[0] == "red"


def test_absent_log_records_no_names_and_unknown(repo, gh, real_runs):
    gh.set(runs=real_runs[4:])  # the fake fails both `run view` calls, like an expired log
    rc, out, _ = mh(repo, "status")
    [rec] = red_records(repo)
    assert (rc, rec["failed_tests"], rec["cause_hint"]) == (3, [], "unknown")
    assert out.splitlines()[1].endswith("; cause unknown")


def test_green_runs_fetch_no_logs(repo, gh, real_runs):
    gh.set(runs=real_runs)
    mh(repo, "status")
    assert not [c for c in gh.calls() if c[:2] == ["run", "view"]]


def test_green_rerun_of_the_red_run_turns_main_green(repo, gh, real_runs):
    """`gh run rerun <id> --failed` keeps the databaseId and bumps the attempt."""
    gh.set(runs=real_runs[4:], logs={RED_RUN: fixture_text("gh_run_log_failed_flaky_test.txt")})
    assert mh(repo, "status")[0] == 3
    rerun = [dict(r, conclusion="success", attempt=2) if str(r["databaseId"]) == RED_RUN else r
             for r in real_runs[4:]]
    gh.set(runs=rerun)
    rc, out, _ = mh(repo, "watch", "--who", "t")
    sha = next(r["headSha"] for r in rerun if str(r["databaseId"]) == RED_RUN)
    assert rc == 0 and out.splitlines() == [f"main green at {sha[:9]} (run {RED_RUN})", "main green; nothing pending"]
    assert mh(repo, "status")[:2] == (0, f"green at {sha[:9]} (run {RED_RUN})")


def test_ledger_skips_a_run_attempt_older_than_the_newest_recorded(repo):
    """Closes the bootstrap race: a `status` on an empty ledger and a watcher
    may each append; only strictly newer (run, attempt) keys land."""
    led = main_health.Ledger(str(repo))
    rec = lambda run, attempt: {"type": "run", "run": run, "attempt": attempt, "conclusion": "failure"}
    assert led.append(rec(10, 1), unique_run=True)
    assert not led.append(rec(9, 1), unique_run=True)
    assert not led.append(rec(10, 1), unique_run=True)
    assert led.append(rec(10, 2), unique_run=True)
    assert [main_health.run_key(r) for r in led.read()] == [(10, 1), (10, 2)]


@pytest.mark.parametrize("log, want", [
    # Real line from run 44212142333: the fetch error itself names android-all.
    ("test (ui)\tUNKNOWN STEP\t2026-11-18T00:59:35.6617086Z java.io.IOException: Server returned HTTP "
     "response code: 429 for URL: https://gcp.mirrors.maven.org/maven2/org/robolectric/android-all-instrumented/"
     "14-robolectric-10818077-i7/android-all-instrumented-14-robolectric-10818077-i7.jar",
     ([], "download")),
    ("> Task :feature:play:impl:compileDebugKotlin FAILED\nFooTest > bar FAILED\nBUILD FAILED in 1m",
     ([":feature:play:impl:compileDebugKotlin", "FooTest.bar"], "compile")),
    # A real test failure next to a download error: the download wins.
    ("FooTest > bar FAILED\n    java.lang.AssertionError at MavenArtifactFetcher.java:130",
     (["FooTest.bar"], "download")),
    ("##[error]The runner has received a shutdown signal.", ([], "infra")),
    ("> Task :konsist:test FAILED\n", ([":konsist:test"], "unknown")),
    ("", ([], "unknown")),
])
def test_parse_failure_hints(log, want):
    got = main_health.parse_failure(log)
    assert (got["failed_tests"], got["cause_hint"]) == want


def test_a_run_with_no_jobs_is_unknown_not_infra():
    """A broken workflow file yields zero jobs: a defect with a culprit, not a rerun."""
    assert main_health.parse_failure("", [])["cause_hint"] == "unknown"
    jobs = json.loads(fixture_text("gh_run_view_jobs_never_started.json"))["jobs"]
    assert main_health.parse_failure("", jobs)["cause_hint"] == "infra"


# Quarantine expiry: the fixture tree has one expired quarantine (a method in
# androidTest), one live one (a class in test) and a past date in main sources.
@pytest.fixture
def qrepo(tmp_path, profile_text):
    tree = FIXTURES / "quarantine_tree"
    files = {str(p.relative_to(tree)): p.read_text() for p in tree.rglob("*.kt")}
    return init_repo(tmp_path / "qrepo", {"PROFILE.md": profile_text, **files})


EXPIRED = "quarantine expired: FullReplayE2ETest.aStoredReplayThatTheResultOpensHasNamedControls #812 since 2026-11-10"


def test_status_reports_only_the_expired_quarantine(qrepo, gh, real_runs):
    gh.set(runs=real_runs)
    rc, out, _ = mh(qrepo, "status")
    assert (rc, out.splitlines()) == (0, ["green at 889eafb35 (run 43640083876)", EXPIRED])


def test_expired_quarantine_keeps_red_exit_code(qrepo, gh, real_runs):
    gh.set(runs=real_runs[4:])
    rc, out, _ = mh(qrepo, "status")
    assert rc == 3 and out.splitlines()[-1] == EXPIRED


def test_watch_reports_expired_quarantine_before_its_verdict(qrepo, gh, real_runs):
    gh.set(runs=real_runs)
    rc, out, _ = mh(qrepo, "watch", "--who", "t")
    assert rc == 0 and out.splitlines()[-2:] == [EXPIRED, "main green; nothing pending"]


@pytest.mark.parametrize("text, want", [
    ('@Ignore("quarantine #7 until 2020-01-01")\nclass FooTest {', "FooTest"),
    ('class FooTest {\n  @Ignore("quarantine #7 until 2020-01-01")\n  @Test fun `a b`() {}', "FooTest.a b"),
    ('@Ignore("quarantine #7 until 2020-01-01")\n', "x/src/test/Foo.kt"),
])
def test_quarantine_target(text, want):
    m = main_health.QUARANTINE.search(text)
    assert main_health.quarantine_target(text, m.end(), "x/src/test/Foo.kt") == want


def test_status_refreshes_stale_ledger(repo, gh, real_runs):
    """A ledger holding green run N must not pass a main whose newer run N+1 failed."""
    gh.set(runs=real_runs)
    assert mh(repo, "status")[0] == 0
    newer = dict(real_runs[0], databaseId=real_runs[0]["databaseId"] + 1, conclusion="failure")
    gh.set(runs=[newer, *real_runs])
    rc, out, _ = mh(repo, "status")
    assert rc == 3 and out.splitlines()[0] == "red"
    assert out.splitlines()[1].startswith(f"main red at {newer['headSha'][:9]} (run {newer['databaseId']})")


def test_status_keeps_ledger_verdict_when_gh_fails(repo, gh, real_runs):
    gh.set(runs=real_runs)
    assert mh(repo, "status")[0] == 0
    gh.set(run_list_error="HTTP 502")
    rc, out, err = mh(repo, "status")
    assert (rc, out) == (0, "green at 889eafb35 (run 43640083876)")
    assert err.startswith("main_health: ledger refresh failed:") and "HTTP 502" in err


def test_watch_writes_and_removes_pidfile(repo, gh, monkeypatch):
    pidfile = repo / ".git" / "agent-builds" / "main-health-watch.pid"
    seen = []

    def list_runs(*a, **kw):
        seen.append(pidfile.read_text() if pidfile.exists() else None)
        return []
    monkeypatch.setattr(main_health, "list_runs", list_runs)
    root = str(repo)
    assert main_health.cmd_watch(argparse.Namespace(who="t"), root, "release.yml", main_health.Ledger(root)) == 0
    assert seen and set(seen) == {str(os.getpid())}
    assert not pidfile.exists()


def test_quarantine_in_resources_ignored(tmp_path, profile_text, gh, real_runs):
    """A Konsist fixture under src/test/resources is test data, not a quarantine of this repo."""
    stale = '@Ignore("quarantine #1 until 2000-01-01")\nclass X {}\n'
    repo = init_repo(tmp_path / "r", {
        "PROFILE.md": profile_text,
        "konsist/src/test/resources/fixtures/S11/sample/src/test/kotlin/X.kt": stale,
        "konsist/src/test/resources/Y.kt": stale,
    })
    gh.set(runs=real_runs)
    assert mh(repo, "status")[:2] == (0, "green at 889eafb35 (run 43640083876)")
    assert main_health.expired_quarantines(str(repo)) == []
    init_repo(tmp_path / "r2", {"PROFILE.md": profile_text, "app/src/test/kotlin/X.kt": stale})
    assert main_health.expired_quarantines(str(tmp_path / "r2")) == ["quarantine expired: X #1 since 2000-01-01"]


# Local mode: `main-check: local` runs the full check on the machine after a
# merge; no GitHub Actions, so no gh call. Each test has a bare origin, a clone
# `co` holding PROFILE.md and a check.sh whose exit code and output are files
# of the commit under test, and a second clone that moves origin/main.
LOCAL_PROFILE = "- main-check: local   # Actions off\n- main-check-cmd: `sh check.sh`   # the full check\n"
CHECK_SH = 'cat out.txt\n[ -x "$MH_TEST_HOOK" ] && "$MH_TEST_HOOK"\nexit "${MH_TEST_RC:-$(cat rc)}"\n'
FAIL_LOG = " FAIL  src/a.test.ts > math > adds\n   × subtracts 5ms\n"


class Trunk:
    def __init__(self, root):
        self.origin = root / "origin.git"
        subprocess.run(["git", "init", "-q", "--bare", "-b", "main", str(self.origin)], check=True)
        self.co = init_repo(root / "co", {"PROFILE.md": LOCAL_PROFILE, "check.sh": CHECK_SH, "rc": "0\n",
                                          "out.txt": "ok\n"})
        git("remote", "add", "origin", str(self.origin), cwd=self.co)
        git("push", "-q", "-u", "origin", "main", cwd=self.co)
        self.other = root / "other"
        git("clone", "-q", str(self.origin), str(self.other), cwd=root)

    def push(self, rc=0, out="ok\n"):
        """A commit on origin/main whose check exits `rc` printing `out`; its sha."""
        git("pull", "-q", "--ff-only", "origin", "main", cwd=self.other)
        (self.other / "rc").write_text(f"{rc}\n")
        (self.other / "out.txt").write_text(out)
        git("add", "-A", cwd=self.other)
        git("commit", "-q", "--allow-empty", "-m", "change", cwd=self.other)
        git("push", "-q", "origin", "main", cwd=self.other)
        return git("rev-parse", "HEAD", cwd=self.other)

    def tip(self):
        return git("rev-parse", "main", cwd=self.origin)

    def records(self):
        path = self.co / ".git" / "agent-builds" / "main-health.jsonl"
        return [json.loads(line) for line in path.read_text().splitlines()] if path.exists() else []


@pytest.fixture
def trunk(tmp_path):
    return Trunk(tmp_path)


def test_local_watch_records_a_green_check_without_calling_gh(trunk, gh):
    tip = trunk.tip()
    rc, out, _ = mh(trunk.co, "watch", "--who", "t")
    [rec] = trunk.records()
    assert (rc, out.splitlines()) == (0, [f"main green at {tip[:9]} (local check)", "main green; nothing pending"])
    assert (rec["type"], rec["source"], rec["sha"], rec["conclusion"]) == ("run", "local", tip, "success")
    log = trunk.co / ".git" / "agent-builds" / f"main-check-{tip[:7]}.log"
    assert rec["log"] == str(log) and log.read_text() == "ok\n"  # the output went to the log, not the terminal
    assert git("rev-parse", "HEAD", cwd=trunk.co / ".git" / "agent-builds" / "main-check") == tip
    assert gh.calls() == []


def test_local_watch_records_a_failing_check_with_its_tests(trunk, gh):
    green = trunk.tip()
    mh(trunk.co, "watch", "--who", "t")
    red = trunk.push(rc=1, out=FAIL_LOG)
    rc, out, _ = mh(trunk.co, "watch", "--who", "t")
    rec = trunk.records()[-1]
    assert (rec["sha"], rec["conclusion"], rec["exit"]) == (red, "failure", 1)
    assert (rec["failed_tests"], rec["cause_hint"]) == (["src/a.test.ts > math > adds", "subtracts"], "test")
    assert rc == 3 and out.splitlines() == [
        f"main red at {red[:9]} (local check), range {green[:9]}..{red[:9]}; "
        "cause test: src/a.test.ts > math > adds, subtracts",
        f"log: {rec['log']}",
        "main red; nothing pending"]
    assert gh.calls() == []


def test_local_check_without_a_recognised_test_line_has_unknown_cause(trunk):
    red = trunk.push(rc=2, out="npm ERR! build exploded\n")
    rc, out, _ = mh(trunk.co, "watch", "--who", "t")
    rec = trunk.records()[-1]
    assert (rc, rec["sha"], rec["failed_tests"], rec["cause_hint"]) == (3, red, [], "unknown")
    assert out.splitlines()[0] == (f"main red at {red[:9]} (local check), range ..{red[:9]} (no green check found); "
                                   "cause unknown")


def test_local_watch_checks_a_tip_that_moved_during_the_check(trunk, monkeypatch, tmp_path):
    hook = tmp_path / "move-main"
    hook.write_text(f"""#!/bin/sh
rm -- "$0"
cd '{trunk.other}' && git pull -q --ff-only origin main && echo 1 > rc && echo moved > out.txt \\
  && git add -A && git commit -q -m moved && git push -q origin main
""")
    hook.chmod(0o755)
    monkeypatch.setenv("MH_TEST_HOOK", str(hook))
    first = trunk.tip()
    rc, out, _ = mh(trunk.co, "watch", "--who", "t")
    second = trunk.tip()
    assert second != first
    assert [(r["sha"], r["conclusion"]) for r in trunk.records()] == [(first, "success"), (second, "failure")]
    assert rc == 3 and out.splitlines()[0] == f"main green at {first[:9]} (local check)"
    assert out.splitlines()[1].startswith(f"main red at {second[:9]} (local check)")


def test_local_watch_outlasts_another_fetch_that_holds_the_ref(trunk):
    tip = trunk.push(rc=0)
    lock = trunk.co / ".git" / "refs" / "remotes" / "origin" / "main.lock"
    lock.touch()
    opener = threading.Timer(1.5, lock.unlink)
    opener.start()
    assert mh(trunk.co, "watch", "--who", "t")[0] == 0
    opener.join()
    assert mh(trunk.co, "status")[1].startswith(f"green at {tip[:9]}")


def test_local_watch_does_not_recheck_a_recorded_tip(trunk):
    mh(trunk.co, "watch", "--who", "t")
    rc, out, _ = mh(trunk.co, "watch", "--who", "t")
    assert (rc, out, len(trunk.records())) == (0, "main green; nothing pending", 1)


def test_local_status_unknown_green_and_pending(trunk, gh):
    first = trunk.tip()
    assert mh(trunk.co, "status")[:2] == (0, f"unknown\npending: {first[:7]} not checked yet")
    assert not (trunk.co / ".git" / "agent-builds" / "main-check").exists()  # status runs no check
    mh(trunk.co, "watch", "--who", "t")
    assert mh(trunk.co, "status")[:2] == (0, f"green at {first[:9]} (local check)")
    second = trunk.push()
    assert mh(trunk.co, "status")[:2] == (0, f"green at {first[:9]} (local check)\npending: {second[:7]} not checked yet")
    assert gh.calls() == []


def test_local_status_red_keeps_todays_lines_and_adds_the_log(trunk, gh):
    green = trunk.tip()
    mh(trunk.co, "watch", "--who", "t")
    red = trunk.push(rc=1, out=FAIL_LOG)
    mh(trunk.co, "watch", "--who", "t")
    newer = trunk.push()
    rc, out, _ = mh(trunk.co, "status")
    log = trunk.records()[-1]["log"]
    assert rc == 3 and out.splitlines() == [
        "red",
        f"main red at {red[:9]} (local check), range {green[:9]}..{red[:9]}; "
        "cause test: src/a.test.ts > math > adds, subtracts",
        f"log: {log}",
        f"pending: {newer[:7]} not checked yet",
        "claim: none (the orchestrator whose merge is the culprit claims)",
        "held: none",
        "hold your PR (`hold --pr N`) unless it is the claimed fix PR"]
    assert gh.calls() == []


def test_local_claim_hold_and_a_green_check_closing_the_incident(trunk, gh):
    trunk.push(rc=1, out=FAIL_LOG)
    mh(trunk.co, "watch", "--who", "t")
    assert mh(trunk.co, "claim", "--who", "a", "--culprit", "abc1234")[0] == 0
    assert mh(trunk.co, "hold", "--pr", "7", "--who", "b")[0] == 0
    out = mh(trunk.co, "status")[1].splitlines()
    assert out[0] == "red" and any(l.startswith("claim: a culprit abc1234") for l in out) and "held: #7" in out
    trunk.push()
    mh(trunk.co, "watch", "--who", "t")
    assert mh(trunk.co, "status")[:2] == (0, f"green at {trunk.tip()[:9]} (local check)")
    assert gh.calls() == []


def test_local_mode_reads_only_local_records_and_github_mode_skips_them(trunk, gh, real_runs):
    ledger = trunk.co / ".git" / "agent-builds"
    ledger.mkdir(exist_ok=True)
    github = {"type": "run", "run": 7, "attempt": 1, "sha": "f" * 40, "conclusion": "failure",
              "created": "2026-01-01T00:00:00Z", "who": "w", "at": "2026-01-01T00:00:01Z",
              "failed_tests": ["FooTest.bar"], "cause_hint": "test"}
    (ledger / "main-health.jsonl").write_text(json.dumps(github) + "\n")
    tip = trunk.tip()
    assert mh(trunk.co, "status")[:2] == (0, f"unknown\npending: {tip[:7]} not checked yet")
    mh(trunk.co, "watch", "--who", "t")
    assert mh(trunk.co, "status")[:2] == (0, f"green at {tip[:9]} (local check)")
    # the same ledger read in GitHub mode: the local record is not a run of the workflow
    (trunk.co / "PROFILE.md").write_text("- release: .github/workflows/release.yml\n")
    gh.set(runs=real_runs)
    assert mh(trunk.co, "status")[:2] == (0, "green at 889eafb35 (run 43640083876)")


@pytest.mark.parametrize("line", ["", "- main-check-cmd: <full check command>\n", "- main-check-cmd:   # nothing\n"])
def test_local_mode_without_a_check_command_names_the_missing_key(trunk, gh, line):
    (trunk.co / "PROFILE.md").write_text("- main-check: local\n" + line)
    for cmd in (["watch", "--who", "t"], ["status"]):
        rc, out, err = mh(trunk.co, *cmd)
        assert rc != 0 and out == "" and "main-check-cmd" in err
    assert trunk.records() == [] and gh.calls() == []


@pytest.mark.parametrize("line, want", [
    ("`sh check.sh`   # the full check", "sh check.sh"),
    ("`pnpm lint && pnpm test` and then `echo nope`", "pnpm lint && pnpm test"),
    ("pnpm test   # no backticks", "pnpm test"),
])
def test_local_check_command_is_the_first_backticked_command(tmp_path, line, want):
    (tmp_path / "PROFILE.md").write_text(f"- main-check: local\n- main-check-cmd: {line}\n")
    assert main_health.local_check_cmd(str(tmp_path)) == want


def test_other_main_check_values_stay_a_workflow(tmp_path, gh, real_runs):
    wf = init_repo(tmp_path / "wf", {"PROFILE.md": "- main-check: .github/workflows/ci.yml\n- main-check-cmd: `sh x`\n"})
    gh.set(runs=real_runs)
    assert mh(wf, "status")[:2] == (0, "green at 889eafb35 (run 43640083876)")
    assert all(c[c.index("--workflow") + 1] == "ci.yml" for c in gh.calls() if c[:2] == ["run", "list"])


@pytest.mark.parametrize("log, want", [
    # vitest: a failing test (inline, then again in the summary) and a `×` line with its duration
    (" FAIL  src/a.test.ts > math > adds\n   × subtracts 5ms\n FAIL  src/a.test.ts > math > adds\n",
     ["src/a.test.ts > math > adds", "subtracts"]),
    # Playwright list reporter: ✘ lines carry an index, a duration and a retry marker; colours are stripped
    ("\x1b[31m  ✘  1 [chromium] › e2e/a.spec.ts:3:1 › opens the home (1.2s)\x1b[39m\n"
     "  ✘  2 [chromium] › e2e/a.spec.ts:3:1 › opens the home (retry #1) (1.0s)\n",
     ["[chromium] › e2e/a.spec.ts:3:1 › opens the home"]),
    ("  ✗ rejects a bad token (3 ms)\n  ✕ jest style\n", ["rejects a bad token", "jest style"]),
    ("FooTest > bar FAILED\n    java.lang.AssertionError\n", ["FooTest.bar"]),
    ("> Task :app:test FAILED\nBUILD FAILED in 1m\n 12 tests, FAIL: none\n", []),
])
def test_parse_local_failure_names_failing_tests(log, want):
    got = main_health.parse_local_failure(log)
    assert (got["failed_tests"], got["cause_hint"]) == (want, "test" if want else "unknown")


def test_parse_local_failure_caps_the_names():
    log = "".join(f" FAIL  t{i}.test.ts > case\n" for i in range(80))
    assert len(main_health.parse_local_failure(log)["failed_tests"]) == main_health.FAILED_CAP


def test_a_second_local_watch_waits_for_the_first_and_runs_no_check(trunk, monkeypatch, tmp_path):
    """#76: two watches in one clone shared the main-check worktree and recorded a false red."""
    runs, started, release = tmp_path / "runs", tmp_path / "started", tmp_path / "release"
    hook = tmp_path / "hold-check"
    hook.write_text(f"""#!/bin/sh
echo run >> '{runs}'
touch '{started}'
while [ ! -e '{release}' ]; do sleep 0.05; done
""")
    hook.chmod(0o755)
    monkeypatch.setenv("MH_TEST_HOOK", str(hook))
    tip = trunk.tip()
    cmd = [sys.executable, str(SCRIPT), "watch", "--who"]
    pipe = dict(cwd=trunk.co, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    first = subprocess.Popen(cmd + ["a"], **pipe)
    second = None
    try:
        deadline = time.time() + 20
        while not started.exists() and time.time() < deadline:
            time.sleep(0.05)
        assert started.exists()
        second = subprocess.Popen(cmd + ["b"], **pipe)
        ready, _, _ = select.select([second.stdout], [], [], 10)  # no lock: b runs its own check, prints nothing
        assert ready, f"second watch printed nothing; checks run: {runs.read_text().count('run')}"
        assert second.stdout.readline().startswith(f"main_health: waiting for the local check of pid {first.pid}")
    finally:
        release.touch()
        out_a, _ = first.communicate(timeout=30)
        out_b, _ = second.communicate(timeout=30) if second else ("", "")
    assert runs.read_text() == "run\n"  # one check ran, not two
    assert [(r["sha"], r["conclusion"], r["who"]) for r in trunk.records()] == [(tip, "success", "a")]
    assert (first.returncode, second.returncode) == (0, 0)
    assert out_b.strip().splitlines()[-1] == "main green; nothing pending"


def once(trunk):
    """PROFILE `- main-check-once: batch` in the checkout the watch runs in."""
    (trunk.co / "PROFILE.md").write_text(LOCAL_PROFILE + "- main-check-once: batch\n")


def lane_suite(trunk, sha, **kw):
    """A `suite` event of the lane on the tree of `sha`."""
    e = {"ts": "2026-12-25T20:57:52Z", "event": "suite", "top": sha[:7], "scope": "full", "result": "green",
         "tree": git("rev-parse", f"{sha}^{{tree}}", cwd=trunk.origin), **kw}
    path = trunk.co / ".git" / "agent-builds" / "lane-events.jsonl"
    path.parent.mkdir(exist_ok=True)
    with path.open("a") as f:
        f.write(json.dumps(e) + "\n")


def test_several_merges_of_a_batch_are_one_check_of_the_last(trunk):
    once(trunk)
    builds = trunk.co / ".git" / "agent-builds"
    builds.mkdir()
    with (builds / "merging.lock").open("w") as lock:  # the lane merges
        fcntl.flock(lock, fcntl.LOCK_EX)
        trunk.push()
        watch = subprocess.Popen([sys.executable, str(SCRIPT), "watch", "--who", "t"], cwd=trunk.co,
                                 stdout=subprocess.PIPE, text=True)
        deadline = time.time() + 20
        while not (builds / "main-health-watch.pid").exists() and time.time() < deadline:
            time.sleep(0.05)
        last = trunk.push()
        with pytest.raises(subprocess.TimeoutExpired):
            watch.wait(timeout=1)
        assert trunk.records() == []
    watch.communicate(timeout=30)
    assert [(r["sha"], r["conclusion"]) for r in trunk.records()] == [(last, "success")]


def test_a_tree_the_lane_tested_in_full_is_green_without_a_run(trunk, gh):
    once(trunk)
    tested = trunk.push(rc=1)  # a run would be red
    lane_suite(trunk, tested)
    assert mh(trunk.co, "status")[1] == f"unknown\npending: {tested[:7]} not checked yet"
    rc, out, _ = mh(trunk.co, "watch", "--who", "t")
    assert (rc, out.splitlines()) == (0, [f"main green at {tested[:9]} (by tree)", "main green; nothing pending"])
    assert not (trunk.co / ".git" / "agent-builds" / "main-check").exists()
    assert mh(trunk.co, "status")[:2] == (0, f"green at {tested[:9]} (by tree)")
    red = trunk.push(rc=1, out=FAIL_LOG)
    assert mh(trunk.co, "watch", "--who", "t")[0] == 3
    assert f"range {tested[:9]}..{red[:9]}" in mh(trunk.co, "status")[1]
    assert mh(trunk.co, "claim", "--who", "a", "--culprit", red[:7])[0] == 0
    fix = trunk.push(rc=1, out="fixed\n")
    lane_suite(trunk, fix)
    assert mh(trunk.co, "watch", "--who", "t")[0] == 0
    assert mh(trunk.co, "status")[:2] == (0, f"green at {fix[:9]} (by tree)")
    assert gh.calls() == []


@pytest.mark.parametrize("events", [
    [{"scope": "affected"}], [{"result": "red"}], [{"result": "discarded"}], [{"event": "compile"}],
    [{"tree": "0" * 40}], [{}, {"result": "red"}], []])
def test_a_tree_the_lane_did_not_find_green_in_full_is_checked_by_a_run(trunk, events):
    once(trunk)
    for e in events:
        lane_suite(trunk, trunk.tip(), **e)
    assert mh(trunk.co, "watch", "--who", "t")[0] == 0
    (rec,) = trunk.records()
    assert "by" not in rec and rec["log"]


def test_without_the_profile_line_a_tested_tree_is_checked_and_a_merging_lane_not_waited_for(trunk):
    lane_suite(trunk, trunk.tip())
    with (trunk.co / ".git" / "agent-builds" / "merging.lock").open("w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        assert mh(trunk.co, "watch", "--who", "t")[0] == 0
    (rec,) = trunk.records()
    assert "by" not in rec and rec["log"]


def test_recheck_appends_a_record_and_a_green_rerun_clears_a_false_red(trunk, monkeypatch, gh):
    green = trunk.tip()
    mh(trunk.co, "watch", "--who", "t")
    red = trunk.push(rc=1, out=FAIL_LOG)
    assert mh(trunk.co, "watch", "--who", "t")[0] == 3
    red_log = trunk.records()[-1]["log"]
    monkeypatch.setenv("MH_TEST_RC", "0")  # the failure was a collision, not the commit
    rc, out, _ = mh(trunk.co, "recheck", red[:7], "--who", "owner")
    recs = trunk.records()
    assert [(r["sha"], r["conclusion"]) for r in recs] == [(green, "success"), (red, "failure"), (red, "success")]
    assert (recs[-1]["who"], recs[-1].get("recheck")) == ("owner", True)
    assert recs[-1]["log"] != red_log and FAIL_LOG in open(red_log).read()  # the red's log is kept
    assert (rc, out.splitlines()) == (0, [f"main green at {red[:9]} (local check)"])
    assert mh(trunk.co, "status")[:2] == (0, f"green at {red[:9]} (local check)")
    assert gh.calls() == []


def test_recheck_that_fails_again_stays_red(trunk):
    red = trunk.push(rc=1, out=FAIL_LOG)
    mh(trunk.co, "watch", "--who", "t")
    rc, out, _ = mh(trunk.co, "recheck", red, "--who", "owner")
    assert [r["conclusion"] for r in trunk.records()] == ["failure", "failure"]
    assert rc == 3 and out.splitlines()[0].startswith(f"main red at {red[:9]} (local check)")


def test_recheck_refuses_a_sha_that_is_not_the_newest_check(trunk):
    old = trunk.tip()
    mh(trunk.co, "watch", "--who", "t")
    new = trunk.push(rc=1, out=FAIL_LOG)
    mh(trunk.co, "watch", "--who", "t")
    rc, out, err = mh(trunk.co, "recheck", old, "--who", "owner")
    assert rc != 0 and out == "" and f"newest local check is {new[:7]}" in err
    assert len(trunk.records()) == 2


def test_recheck_is_local_mode_only(repo, gh, real_runs):
    rc, out, err = mh(repo, "recheck", "abc1234", "--who", "owner")
    assert rc != 0 and "main-check: local" in err and "gh run rerun" in err
