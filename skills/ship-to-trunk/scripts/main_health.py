#!/usr/bin/env python3
"""Main health for trunk runs with `pr-check: none`: one shared ledger per clone.

The ledger lives in the git common dir (shared by every worktree, never
committed): <git-common-dir>/agent-builds/main-health.jsonl, append-only.

  watch   background job (pidfile agent-builds/main-health-watch.pid while
          it runs; the lane starts it after a merge): waits for main's CI (newest queued/running run of
          the main workflow) until nothing is pending, records each run
          attempt that ended success or failure (cancelled runs are skipped;
          a `gh run rerun` is a newer attempt of the same run), prints one
          line per state change. Exit 0 green or unknown, 3 red.
  status  records finished runs newer than the ledger, then reads it:
          green|red|unknown before `gh pr merge`; red adds sha, range, cause,
          first failing tests, claim and held PRs. Exit 0 green or unknown,
          3 red (hold the PR). A red whose newest run is infra with no
          failed tests (no job started: Actions off, billing) reads
          `unknown`, with the reason, not red.
  claim   who fixes red main (--culprit sha|PR, --fix-pr N). Refused while
          another owner's claim is younger than 30 min; --takeover after.
  hold    record a PR held back while main is red.
  held    held PRs still open: merge them once main is green.

A red run's ledger record carries `failed_tests` (`Class.method` from
`gh run view <id> --log-failed`, else the failed Gradle task paths; at most
50) and `cause_hint`: infra (no job started, runner lost), download
(Robolectric android-all or Gradle artifact fetch), compile, test or unknown.

`status` and `watch` also print `quarantine expired: <Class> #<N> since
<date>` for each `@Ignore("quarantine #<N> until <YYYY-MM-DD>")` in src/test
or src/androidTest Kotlin sources (resources excluded) whose date is past; exit codes ignore it.

Local mode (GitHub Actions off): PROFILE `- main-check: local` and
`- main-check-cmd:` (the full check, in backticks); no gh call. `watch`
fetches origin; an origin/main tip with no local record is checked out
detached in the reusable worktree <git-common-dir>/agent-builds/main-check,
the command runs there with `sh -c` (output to
agent-builds/main-check-<sha7>.log, never the terminal; the command installs
what it needs) and the run is recorded (`"source": "local"`, sha,
conclusion, log, failed_tests, cause_hint). It then fetches again, checks a
tip that moved meanwhile and exits once the tip is checked. One local check runs per clone: `watch` and `recheck` hold
an flock on agent-builds/main-check.lock for their whole run (a second one
prints `main_health: waiting for the local check of pid <n>` and waits, then
finds the tip recorded). `failed_tests`
are the log's vitest/jest `FAIL`, `✗`/`✕`/`×`, Playwright `✘` and Gradle
`Class > test FAILED` lines (cause_hint `test`, else `unknown`). `status`
reads only local records, adds the log path to a red and `pending: <sha7>
not checked yet` while the origin/main tip has no record (the verdict stays
the newest record's).

PROFILE `- main-check-once: batch` (local mode; for a project whose lane suite
is the same command as main-check-cmd): `watch` waits while the lane merges a
batch (flock on agent-builds/merging.lock), so several merges are one check of
the last. A tip whose tree is the one the lane's newest full suite run on that
tree found green (`suite` events in agent-builds/lane-events.jsonl) is
recorded green without a run (`"by": "tree"`, shown as `by tree`). After an
affected run, a red one or an unknown tree the command runs. Without the line
every tip is checked by a run.

  recheck <sha>  local mode only: reruns main-check-cmd on <sha>, which must be
          the newest local check's sha (a false red: two checks collided, a
          flake), and appends a new record (`"recheck": true`, its own log
          main-check-<sha7>-r<n>.log; the red's log stays). The verdict is the
          newest record, so a green recheck clears the red. Exit 0 green, 3 red.

Workflow (GitHub mode): --workflow, else PROFILE `- main-check:`, else the
basename of PROFILE `- release:`. Local mode is PROFILE `- main-check: local`
unless --workflow is given.
"""
import argparse
import contextlib
import fcntl
import json
import os
import re
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

LOCK_WAIT_S = 30
LOCK_STALE_S = 120
CLAIM_TTL_S = 30 * 60
WATCH_INTERVAL_S = 30
FETCH_TRIES = 20
RUN_FIELDS = "databaseId,attempt,headSha,status,conclusion,createdAt"
GREEN, RED = "success", "failure"
FAILED_CAP = 50
SHOWN_TESTS = 3
# `gh run view --log-failed` prefixes each line with "<job>\t<step>\t<timestamp> ".
LOG_PREFIX = re.compile(r"^(?:[^\t]*\t[^\t]*\t)?\ufeff?(?:\d{4}-\d\d-\d\dT[\d:.]+Z ?)?")
TEST_FAILED = re.compile(r"^([\w.$]+) > (.+) FAILED$")
TASK_FAILED = re.compile(r"^> Task (:\S+) FAILED$")
COMPILE_TASK = re.compile(r":(?:compile\w*(?:Kotlin|Java\w*)|ksp\w*Kotlin|kapt\w*Kotlin)$")
DOWNLOAD = re.compile(r"MavenArtifactFetcher|org/robolectric/android-all|Could not GET 'http|Could not download ")
RUNNER_LOST = re.compile(r"runner has received a shutdown signal|lost communication with the server", re.I)
QUARANTINE = re.compile(r'@Ignore\(\s*"quarantine #(\d+) until (\d{4}-\d\d-\d\d)"\s*\)')
CLASS_DECL = re.compile(r"\b(?:class|object)\s+(\w+)")
NEXT_DECL = re.compile(r"\b(?:class|object)\s+(\w+)|\bfun\s+(`[^`]+`|\w+)")
ANSI = re.compile(r"\x1b\[[0-9;]*[A-Za-z]")
LOCAL_TEST = re.compile(r"^\s*(FAIL|[✗✕×✘])\s+(.+?)\s*$")  # vitest, jest, Playwright; Gradle uses TEST_FAILED
TEST_TIME = re.compile(r"\s+\(?\d+(?:\.\d+)?\s?m?s\)?$")
RETRY = re.compile(r"\s*\(retry #\d+\)$")
PW_INDEX = re.compile(r"^\d+\s+")


def sh(*cmd, cwd=None, check=True):
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, check=check).stdout.strip()


def gh_json(*args, root):
    try:
        return json.loads(sh("gh", *args, cwd=root) or "null")
    except subprocess.CalledProcessError as e:
        sys.exit(f"main_health: gh {' '.join(args)} failed: {e.stderr.strip()}")


def now():
    return datetime.now(timezone.utc)


def stamp():
    return now().strftime("%Y-%m-%dT%H:%M:%SZ")


def age_s(ts):
    return (now() - datetime.fromisoformat(ts.replace("Z", "+00:00"))).total_seconds()


def profile_value(root, key):
    """`- <key>: <value>` from PROFILE.md (trailing `# comment` stripped)."""
    profile = Path(root) / "PROFILE.md"
    if profile.exists():
        m = re.search(rf"^-\s*{re.escape(key)}:\s*([^\s#]+)", profile.read_text(), re.M)
        if m and not m.group(1).startswith("<"):
            return m.group(1)
    return None


def workflow(root, explicit):
    for v in (explicit, profile_value(root, "main-check"), profile_value(root, "release")):
        if v:
            return Path(v).name
    sys.exit("main_health: no workflow: pass --workflow or set PROFILE `- main-check:` / `- release:`")


def local_mode(root, explicit):
    return not explicit and (profile_value(root, "main-check") or "").lower() == "local"


def local_check_cmd(root):
    """The full check of local mode: the first backticked command on PROFILE `- main-check-cmd:`."""
    profile = Path(root) / "PROFILE.md"
    if profile.exists():
        m = re.search(r"^-\s*main-check-cmd:[ \t]*([^\n]*)", profile.read_text(), re.M)
        if m:
            t = re.search(r"`([^`]+)`", m.group(1))
            cmd = (t.group(1) if t else m.group(1).split("#")[0]).strip()
            if cmd and not cmd.startswith("<"):
                return cmd
    sys.exit("main_health: PROFILE `- main-check: local` needs `- main-check-cmd:` with the full check as a backticked command")


class Ledger:
    def __init__(self, root):
        common = Path(sh("git", "rev-parse", "--path-format=absolute", "--git-common-dir", cwd=root))
        d = common / "agent-builds"
        d.mkdir(exist_ok=True)
        self.path = d / "main-health.jsonl"
        self.lock = d / "main-health.lock"
        self.pid = d / "main-health-watch.pid"  # the live `watch`, for the lane's alive check
        self.check_lock = d / "main-check.lock"  # flock: one local check per clone

    def read(self):
        if not self.path.exists():
            return []
        return [json.loads(line) for line in self.path.read_text().splitlines() if line.strip()]

    def append(self, rec, unique_run=False):
        """Append under a mkdir lock; unique_run skips a run that is not new
        (see is_new: several watchers may see the same run, and a bootstrap
        may race a watcher)."""
        deadline = time.time() + LOCK_WAIT_S
        while True:
            try:
                self.lock.mkdir()
                break
            except FileExistsError:
                try:
                    if time.time() - self.lock.stat().st_mtime > LOCK_STALE_S:
                        self.lock.rmdir()
                        continue
                except FileNotFoundError:
                    continue
                if time.time() > deadline:
                    sys.exit(f"main_health: ledger locked > {LOCK_WAIT_S}s: {self.lock}")
                time.sleep(0.1)
        try:
            if unique_run and not self.is_new(rec):
                return False
            with self.path.open("a") as f:
                f.write(json.dumps(rec) + "\n")
            return True
        finally:
            self.lock.rmdir()

    def is_new(self, rec):
        """A GitHub run attempt newer than the newest one recorded, or a local
        check of a sha with no local record."""
        runs = [r for r in self.read() if r.get("type") == "run"]
        if rec.get("source") == "local":
            return all(r["sha"] != rec["sha"] for r in runs if r.get("source") == "local")
        keys = [run_key(r) for r in runs if r.get("source") != "local"]
        return not keys or run_key(rec) > max(keys)


class State:
    """Derived from the ledger: latest run verdict and the open incident
    (everything after the last green run)."""

    def __init__(self, records, local=False):
        """`local`: the runs are the `source: local` records, else the GitHub ones."""
        is_run = lambda r: r.get("type") == "run" and (r.get("source") == "local") == local
        runs = [r for r in records if is_run(r)]
        self.last = runs[-1] if runs else None
        greens = [i for i, r in enumerate(records) if is_run(r) and r["conclusion"] == GREEN]
        self.green = records[greens[-1]] if greens else None
        start = greens[-1] + 1 if greens else 0
        incident = records[start:]
        self.reds = [r for r in incident if is_run(r) and r["conclusion"] == RED]
        self.claim = None
        for r in incident:
            if r.get("type") != "claim":
                continue
            if self.claim and r["who"] == self.claim["who"]:
                self.claim = {**self.claim, **{k: v for k, v in r.items() if v is not None}}
            else:
                self.claim = dict(r)
        self.holds = [r for r in records if r.get("type") == "hold"]
        self.incident_holds = [r for r in incident if r.get("type") == "hold"]

    @property
    def infra_only(self):
        """The newest run is red with no job started and no failed test: CI did not run."""
        last = self.last
        return bool(last) and last["conclusion"] == RED and last.get("cause_hint") == "infra" \
            and not last.get("failed_tests")

    @property
    def verdict(self):
        if not self.last:
            return "unknown"
        if self.last["conclusion"] == GREEN:
            return "green"
        return "unknown" if self.infra_only else "red"


def parse_failure(log, jobs=None):
    """`failed_tests` and `cause_hint` from `gh run view --log-failed` text.
    jobs (`gh run view --json jobs`, fetched only for an empty log) tells a
    run whose jobs never started from a log that is merely missing."""
    tests, tasks = {}, {}
    download = runner_lost = False
    for raw in log.splitlines():
        line = LOG_PREFIX.sub("", raw, count=1).rstrip()
        m = TEST_FAILED.match(line)
        if m:
            tests[f"{m[1]}.{m[2]}"] = None
        m = TASK_FAILED.match(line)
        if m:
            tasks[m[1]] = None
        download = download or bool(DOWNLOAD.search(line))
        runner_lost = runner_lost or bool(RUNNER_LOST.search(line))
    never_started = not log.strip() and bool(jobs) and not any(j.get("steps") for j in jobs)
    if runner_lost or never_started:
        hint = "infra"
    elif download:
        hint = "download"
    elif any(COMPILE_TASK.search(t) for t in tasks):
        hint = "compile"
    elif tests:
        hint = "test"
    else:
        hint = "unknown"
    if hint == "compile":
        names = [t for t in tasks if COMPILE_TASK.search(t)] + list(tests)
    else:
        names = list(tests or tasks)
    return {"failed_tests": names[:FAILED_CAP], "cause_hint": hint}


def red_details(root, run_id, attempt):
    """Failure fields for a red run attempt. gh errors (log expired, offline)
    leave the log empty: no names, hint from the jobs when they load, else unknown."""
    view = ["gh", "run", "view", str(run_id), "--attempt", str(attempt)]
    r = subprocess.run([*view, "--log-failed"], cwd=root, capture_output=True, text=True)
    log = r.stdout if r.returncode == 0 else ""
    jobs = None
    if not log.strip():
        r = subprocess.run([*view, "--json", "jobs"], cwd=root, capture_output=True, text=True)
        try:
            jobs = json.loads(r.stdout)["jobs"] if r.returncode == 0 else None
        except (ValueError, KeyError, TypeError):
            jobs = None
    return parse_failure(log, jobs)


def run_key(rec):
    """(run id, attempt): `gh run rerun` keeps the id and bumps the attempt.
    Ledger lines from before attempts were recorded count as attempt 1."""
    return rec["run"], rec.get("attempt") or 1


def run_record(run, who, root):
    rec = {"type": "run", "run": run["databaseId"], "attempt": run.get("attempt") or 1, "sha": run["headSha"],
           "conclusion": run["conclusion"], "created": run["createdAt"], "who": who, "at": stamp()}
    if run["conclusion"] == RED:
        rec.update(red_details(root, rec["run"], rec["attempt"]))
    return rec


def quarantine_target(text, end, path):
    """The annotated class, `Class.method` for an annotated test, else the file."""
    decl = NEXT_DECL.search(text, end)
    if decl and decl[1]:
        return decl[1]
    owners = CLASS_DECL.findall(text, 0, end)
    owner = owners[-1] if owners else path
    return f"{owner}.{decl[2].strip('`')}" if decl else owner


def expired_quarantines(root):
    """`quarantine expired: …` lines for quarantines whose date is before today."""
    listed = sh("git", "ls-files", "-z", "-co", "--exclude-standard", "--",
                ":(glob)**/src/test/**/*.kt", ":(glob)**/src/androidTest/**/*.kt",
                ":(exclude,glob)**/src/*/resources/**", cwd=root, check=False)
    today = datetime.now().date().isoformat()  # local date: the day the quarantine's author meant
    lines = []
    for rel in filter(None, listed.split("\0")):
        f = Path(root) / rel
        if not f.is_file():
            continue
        text = f.read_text(errors="replace")
        for m in QUARANTINE.finditer(text):
            if m[2] < today:
                lines.append(f"quarantine expired: {quarantine_target(text, m.end(), rel)} #{m[1]} since {m[2]}")
    return lines


def print_expired_quarantines(root):
    for line in expired_quarantines(root):
        print(line, flush=True)


def failure_summary(red):
    """`<cause>: <first tests>, +N more`; ledger lines from before the fields read unknown."""
    names = red.get("failed_tests") or []
    hint = red.get("cause_hint", "unknown")
    if not names:
        return hint
    more = len(names) - SHOWN_TESTS
    tail = f", +{more}{'+' if len(names) >= FAILED_CAP else ''} more" if more > 0 else ""
    return f"{hint}: {', '.join(names[:SHOWN_TESTS])}{tail}"


def list_runs(root, wf, limit=30, status=None):
    args = ["run", "list", "--workflow", wf, "--branch", "main", "-L", str(limit), "--json", RUN_FIELDS]
    if status:
        args += ["--status", status]
    return gh_json(*args, root=root) or []


def where(rec):
    if rec.get("source") == "local":
        return "by tree" if rec.get("by") == "tree" else "local check"
    return f"run {rec['run']}"


def last_green_sha(root, wf, state):
    if state.green or wf is None:
        return state.green["sha"] if state.green else None
    runs = list_runs(root, wf, limit=1, status=GREEN)
    return runs[0]["headSha"] if runs else None


def red_line(root, wf, state):
    red = state.reds[-1] if state.reds else state.last
    base = last_green_sha(root, wf, state)
    kind = "check" if wf is None else "run"
    rng = f"{base[:9]}..{red['sha'][:9]}" if base else f"..{red['sha'][:9]} (no green {kind} found)"
    return f"main red at {red['sha'][:9]} ({where(red)}), range {rng}; cause {failure_summary(red)}"


def verdict_lines(root, wf, state):
    """What a verdict change prints: the green line, the red line (a local
    check adds its log path), or why the verdict is unknown."""
    if state.verdict == "green":
        return [f"main green at {state.last['sha'][:9]} ({where(state.last)})"]
    if state.verdict == "unknown":
        return [unknown_reason(state)] if state.infra_only else []
    red = state.reds[-1] if state.reds else state.last
    return [red_line(root, wf, state)] + ([f"log: {red['log']}"] if red.get("log") else [])


def unknown_reason(state):
    return f"unknown: last run {state.last['run']} infra (no job started)"


def say(lines):
    for line in lines:
        print(line, flush=True)


def claim_line(state):
    c = state.claim
    if not c:
        return "claim: none (the orchestrator whose merge is the culprit claims)"
    fix = f", fix PR #{c['fix_pr']}" if c.get("fix_pr") else ""
    return f"claim: {c['who']} culprit {c['culprit']}{fix}, {int(age_s(c['at']) // 60)} min ago"


def record_new_runs(root, wf, led, who):
    """Record finished success/failure run attempts newer than the last
    recorded one (a rerun of the same id counts as newer), oldest first; an
    empty ledger takes only the newest. Queried by conclusion: superseded
    pushes cancel most runs, so an unfiltered list can hold no finished run
    at all. Returns them."""
    state = State(led.read())
    floor = run_key(state.last) if state.last else None
    finished = list_runs(root, wf, limit=10, status=GREEN) + list_runs(root, wf, limit=10, status=RED)
    key = lambda r: (r["databaseId"], r.get("attempt") or 1)
    done = sorted((r for r in finished if floor is None or key(r) > floor), key=key)
    if floor is None:
        done = done[-1:]
    return [r for r in done if led.append(run_record(r, who, root), unique_run=True)]


def git(*args, cwd):
    r = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"main_health: git {' '.join(args)} failed: {r.stderr.strip()}")
    return r.stdout.strip()


def origin_tip(root):
    """origin/main after a fetch. Another session's fetch may move or lock the
    ref in the same moment; giving up then would leave the tip unchecked."""
    for _ in range(FETCH_TRIES - 1):
        r = subprocess.run(["git", "fetch", "-q", "origin", "main"], cwd=root, capture_output=True, text=True)
        if "cannot lock ref" not in r.stderr:
            break
        time.sleep(1)
    git("fetch", "-q", "origin", "main", cwd=root)
    return git("rev-parse", "origin/main", cwd=root)


def local_runs(records):
    return [r for r in records if r.get("type") == "run" and r.get("source") == "local"]


def parse_local_failure(log):
    """`failed_tests` and `cause_hint` from a local check's log, best effort:
    vitest/jest `FAIL` and `✗`/`✕`/`×` lines, Playwright `✘` lines, Gradle
    `Class > test FAILED` lines."""
    tests = {}
    for raw in log.splitlines():
        line = ANSI.sub("", raw).rstrip()
        m = TEST_FAILED.match(line)
        if m:
            tests[f"{m[1]}.{m[2]}"] = None
            continue
        m = LOCAL_TEST.match(line)
        if m:
            name = RETRY.sub("", TEST_TIME.sub("", m[2]))
            name = PW_INDEX.sub("", name) if m[1] == "✘" else name
            if name:
                tests[name] = None
    return {"failed_tests": list(tests)[:FAILED_CAP], "cause_hint": "test" if tests else "unknown"}


@contextlib.contextmanager
def local_check_lock(led):
    """Hold the clone's one local-check slot (flock, released when the process
    ends); a second holder says whom it waits for and blocks."""
    with open(led.check_lock, "a+") as f:
        try:
            fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            f.seek(0)
            holder = f.read().strip() or "?"
            print(f"main_health: waiting for the local check of pid {holder} ({led.check_lock})", flush=True)
            fcntl.flock(f, fcntl.LOCK_EX)
        f.seek(0)
        f.truncate()
        f.write(str(os.getpid()))
        f.flush()
        yield


def run_local_check(root, led, cmd, sha, who, log_name=None):
    """Check `sha` out in the reusable worktree (created on first use), run the
    command there with its output in the log, and return the run record.
    Callers hold local_check_lock."""
    d = led.path.parent
    wt = d / "main-check"
    if (wt / ".git").exists():
        git("checkout", "-q", "-f", "--detach", sha, cwd=wt)
        git("clean", "-fdq", cwd=wt)
    else:
        git("worktree", "prune", cwd=root)
        git("worktree", "add", "-q", "--detach", str(wt), sha, cwd=root)
    log = d / (log_name or f"main-check-{sha[:7]}.log")
    created = stamp()
    with log.open("w") as f:
        rc = subprocess.run(["sh", "-c", cmd], cwd=wt, stdin=subprocess.DEVNULL, stdout=f,
                            stderr=subprocess.STDOUT).returncode
    rec = {"type": "run", "source": "local", "sha": sha, "conclusion": GREEN if rc == 0 else RED,
           "exit": rc, "log": str(log), "created": created, "who": who, "at": stamp()}
    if rc:
        rec.update(parse_local_failure(log.read_text(errors="replace")))
    return rec


def wait_for_batch(led):
    """Block while the lane merges a batch; the flock goes with the lane's process."""
    with open(led.path.parent / "merging.lock", "a") as f:
        fcntl.flock(f, fcntl.LOCK_SH)


def tree_record(root, led, sha, who):
    """A green record for `sha` when the lane's newest full suite run on its tree was green, else None."""
    events = led.path.parent / "lane-events.jsonl"
    if not events.exists():
        return None
    tree = git("rev-parse", f"{sha}^{{tree}}", cwd=root)
    newest = None
    with events.open(errors="replace") as f:
        for line in f:
            if tree not in line:
                continue
            try:
                e = json.loads(line)
            except ValueError:
                continue
            if e.get("event") == "suite" and e.get("tree") == tree and e.get("scope") == "full" \
                    and e.get("result") in ("green", "red"):
                newest = e
    if not newest or newest["result"] != "green":
        return None
    return {"type": "run", "source": "local", "by": "tree", "sha": sha, "conclusion": GREEN,
            "tested": newest["top"], "tested_at": newest["ts"], "created": stamp(), "who": who, "at": stamp()}


def pending_line(root, led):
    """`pending: <sha7> not checked yet` while the fetched origin/main tip has no local record."""
    try:
        tip = origin_tip(root)
    except SystemExit as e:
        print(f"main_health: origin refresh failed: {str(e.code).removeprefix('main_health: ')}", file=sys.stderr)
        return None
    if any(r["sha"] == tip for r in local_runs(led.read())):
        return None
    return f"pending: {tip[:7]} not checked yet"


def cmd_watch(a, root, wf, led):
    if wf is None:
        with local_check_lock(led):  # the pidfile names the watch that holds the check
            return watch_with_pidfile(a, root, wf, led)
    return watch_with_pidfile(a, root, wf, led)


def watch_with_pidfile(a, root, wf, led):
    led.pid.write_text(str(os.getpid()))
    try:
        return watch_local(a, root, led) if wf is None else watch_loop(a, root, wf, led)
    finally:
        led.pid.unlink(missing_ok=True)


def watch_loop(a, root, wf, led):
    prev = State(led.read()).verdict
    changed = False
    while True:
        runs = list_runs(root, wf)
        for _ in record_new_runs(root, wf, led, a.who):
            state = State(led.read())
            if state.verdict != prev:
                say(verdict_lines(root, wf, state))
                prev, changed = state.verdict, True
        pending = [r for r in runs if r["status"] != "completed"]
        if not pending:
            break
        newest = max(pending, key=lambda r: r["databaseId"])
        # Exit code ignored: success, failure and cancel are all read back from the run list.
        subprocess.run(["gh", "run", "watch", str(newest["databaseId"]), "--exit-status",
                        "-i", str(WATCH_INTERVAL_S)], cwd=root, capture_output=True, text=True)
    return watch_done(root, wf, State(led.read()), changed)


def watch_local(a, root, led):
    """Check every origin/main tip that has no local record, the newest tip last."""
    cmd = local_check_cmd(root)
    once = profile_value(root, "main-check-once") == "batch"
    prev = State(led.read(), local=True).verdict
    changed = False
    while True:
        if once:
            wait_for_batch(led)
        tip = origin_tip(root)
        if any(r["sha"] == tip for r in local_runs(led.read())):
            break
        rec = tree_record(root, led, tip, a.who) if once else None
        led.append(rec or run_local_check(root, led, cmd, tip, a.who), unique_run=True)
        state = State(led.read(), local=True)
        if state.verdict != prev:
            say(verdict_lines(root, None, state))
            prev, changed = state.verdict, True
    return watch_done(root, None, State(led.read(), local=True), changed)


def watch_done(root, wf, state, changed):
    if state.verdict != "green" and not changed:
        say(verdict_lines(root, wf, state))
    print_expired_quarantines(root)
    print(f"main {state.verdict}; nothing pending", flush=True)
    return 3 if state.verdict == "red" else 0


def cmd_recheck(a, root, wf, led):
    if wf is not None:
        sys.exit("main_health: recheck is for PROFILE `- main-check: local`; in GitHub mode `gh run rerun <id>` "
                 "and `status` records the new attempt")
    cmd = local_check_cmd(root)
    with local_check_lock(led):
        r = subprocess.run(["git", "rev-parse", "--verify", "-q", f"{a.sha}^{{commit}}"], cwd=root,
                           capture_output=True, text=True)
        if r.returncode:
            sys.exit(f"main_health: recheck: no commit {a.sha} (fetch first?)")
        sha = r.stdout.strip()
        runs = local_runs(led.read())
        if not runs or runs[-1]["sha"] != sha:
            newest = runs[-1]["sha"][:7] if runs else "none"
            sys.exit(f"main_health: recheck {sha[:7]}: the newest local check is {newest}; "
                     "only it decides the verdict (`watch` checks a new tip)")
        n = sum(1 for r in runs if r["sha"] == sha) + 1
        rec = run_local_check(root, led, cmd, sha, a.who, log_name=f"main-check-{sha[:7]}-r{n}.log")
        led.append({**rec, "recheck": True})
    state = State(led.read(), local=True)
    say(verdict_lines(root, None, state))
    return 3 if state.verdict == "red" else 0


def cmd_status(a, root, wf, led):
    pending = None
    if wf is None:
        pending = pending_line(root, led)
    else:
        try:
            record_new_runs(root, wf, led, "status")
        except SystemExit as e:  # gh_json exits on a gh error: keep the ledger verdict
            print(f"main_health: ledger refresh failed: {str(e.code).removeprefix('main_health: ')}", file=sys.stderr)
    state = State(led.read(), local=wf is None)
    if state.verdict == "green":
        print(f"green at {state.last['sha'][:9]} ({where(state.last)})")
    else:
        print(state.verdict)
        say(verdict_lines(root, wf, state))
    if pending:
        print(pending)
    if state.verdict != "red":
        print_expired_quarantines(root)
        return 0
    print(claim_line(state))
    held = sorted({h["pr"] for h in state.incident_holds})
    print("held: " + (" ".join(f"#{p}" for p in held) if held else "none"))
    print("hold your PR (`hold --pr N`) unless it is the claimed fix PR")
    print_expired_quarantines(root)
    return 3


def cmd_claim(a, root, wf, led):
    state = State(led.read(), local=wf is None)
    if state.verdict != "red":
        sys.exit(f"main_health: main is {state.verdict}; nothing to claim")
    c = state.claim
    takeover = False
    if c and c["who"] != a.who:
        age = age_s(c["at"])
        if age < CLAIM_TTL_S:
            sys.exit(f"main_health: claimed — {claim_line(state)}; takeover after {CLAIM_TTL_S // 60} min")
        if not a.takeover:
            sys.exit(f"main_health: stale — {claim_line(state)}; rerun with --takeover to take it")
        if c.get("fix_pr"):
            pr = gh_json("pr", "view", str(c["fix_pr"]), "--json", "state,mergedAt", root=root)
            if pr["state"] == "MERGED" and not any(r["created"] > pr["mergedAt"] for r in state.reds):
                sys.exit(f"main_health: fix PR #{c['fix_pr']} merged and no red run since; wait for the watcher")
        takeover = True
    led.append({"type": "claim", "who": a.who, "culprit": a.culprit, "fix_pr": a.fix_pr,
                "takeover": takeover or None, "at": stamp()})
    print(claim_line(State(led.read())) + (" (takeover)" if takeover else ""))
    return 0


def cmd_hold(a, root, wf, led):
    led.append({"type": "hold", "pr": a.pr, "who": a.who, "at": stamp()})
    print(f"held #{a.pr}; merge it once `status` is green (rerun rule applies)")
    return 0


def cmd_held(a, root, wf, led):
    state = State(led.read(), local=wf is None)
    seen = {}
    for h in state.holds:
        seen.setdefault(h["pr"], h)
    open_prs = [h for p, h in seen.items()
                if gh_json("pr", "view", str(p), "--json", "state", root=root)["state"] == "OPEN"]
    print(f"main {state.verdict}")
    for h in open_prs:
        print(f"#{h['pr']} held by {h['who']} at {h['at']}")
    if not open_prs:
        print("held: none")
    return 0


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--workflow", help="workflow file or name; default from PROFILE")
    sub = p.add_subparsers(dest="cmd", required=True)
    w = sub.add_parser("watch")
    w.add_argument("--who", default="watcher")
    sub.add_parser("status")
    c = sub.add_parser("claim")
    c.add_argument("--who", required=True)
    c.add_argument("--culprit", required=True)
    c.add_argument("--fix-pr", type=int)
    c.add_argument("--takeover", action="store_true")
    h = sub.add_parser("hold")
    h.add_argument("--pr", type=int, required=True)
    h.add_argument("--who", required=True)
    sub.add_parser("held")
    r = sub.add_parser("recheck")
    r.add_argument("sha")
    r.add_argument("--who", required=True)
    a = p.parse_args()
    root = sh("git", "rev-parse", "--show-toplevel")
    if local_mode(root, a.workflow):
        local_check_cmd(root)  # a missing command fails every subcommand, before anything runs
        wf = None
    else:
        wf = workflow(root, a.workflow)
    led = Ledger(root)
    return {"watch": cmd_watch, "status": cmd_status, "claim": cmd_claim,
            "hold": cmd_hold, "held": cmd_held, "recheck": cmd_recheck}[a.cmd](a, root, wf, led)


if __name__ == "__main__":
    sys.exit(main())
