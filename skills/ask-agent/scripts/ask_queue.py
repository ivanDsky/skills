#!/usr/bin/env python3
"""Question queue between a project's agents and its one ask agent.

Any agent adds questions and notes; only the ask agent shows them to the user
and records answers. The queue file is the truth; a Paseo message is only the
doorbell ("queue changed") and the carrier of the answer.

State: <git-common-dir>/ask-queue/queue.json (items) and agent.json (the
registered ask agent; hooks/pre/ask-guard.ts blocks the ask tool of every other
agent of the project while it exists).

Exit codes: 0 ok, 1 error, 3 the question changed while it was on screen (ask
again), 4 no live ask agent (the item is saved, nobody was told).
"""
import argparse
import fcntl
import json
import os
import subprocess
import sys
import time
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1] / "SKILL.md"
URGENCY = ["now", "soon", "later"]
WAITING = {"open", "shown"}
FIELDS = {"kind": str, "title": str, "context": str, "options": list, "recommended": str,
          "topic": str, "blocks": str, "urgency": str, "approval": bool, "links": list}


class Fail(Exception):
    def __init__(self, message, code=1):
        super().__init__(message)
        self.code = code


def now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def git(cwd, *args):
    p = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True)
    if p.returncode:
        raise Fail(f"git {' '.join(args)}: {p.stderr.strip()}")
    return p.stdout.strip()


def me():
    return os.environ.get("PASEO_AGENT_ID", "")


def paseo(*args, env=None):
    cli = os.environ.get("PASEO_CLI") or "paseo"
    p = subprocess.run([cli, *args], capture_output=True, text=True, env=env)
    if p.returncode:
        raise Fail(f"paseo {' '.join(args[:2])}: {(p.stderr or p.stdout).strip()[-400:]}")
    return p.stdout


def paseo_json(*args, env=None):
    return json.loads(paseo(*args, "--json", env=env))


def is_live(agent_id):
    """False when the agent is archived or deleted. `closed` still counts: a message revives it."""
    try:
        return not paseo_json("agent", "inspect", agent_id)["Archived"]
    except Fail:
        return False


def send(agent_id, text):
    if not agent_id or not is_live(agent_id):
        return False
    try:
        paseo("send", agent_id, "--no-wait", "--behavior", "steer", "--prompt", text)
        return True
    except Fail as e:
        print(f"send to {agent_id} failed: {e}", file=sys.stderr)
        return False


class Store:
    def __init__(self):
        # An agent's project is the folder it was launched in: a shell that has cd-ed away must not pick another queue.
        caller = paseo_json("agent", "inspect", me()) if me() else {"Cwd": os.getcwd(), "Name": ""}
        self.cwd, self.caller_name = caller["Cwd"], caller["Name"]
        self.dir = Path(git(self.cwd, "rev-parse", "--path-format=absolute", "--git-common-dir")) / "ask-queue"
        self.queue = self.dir / "queue.json"
        self.registration = self.dir / "agent.json"

    @contextmanager
    def open(self):
        """The queue under an exclusive lock; saved when the block ends without an error."""
        self.dir.mkdir(parents=True, exist_ok=True)
        with open(self.dir / "lock", "w") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            data = json.loads(self.queue.read_text()) if self.queue.exists() else {"next": 1, "items": {}}
            yield data
            self._write(self.queue, data)

    def _write(self, path, data):
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(data, indent=1, ensure_ascii=False))
        tmp.replace(path)

    def agent(self):
        return json.loads(self.registration.read_text()) if self.registration.exists() else None

    def register(self, agent):
        self._write(self.registration, agent)

    def unregister(self):
        self.registration.unlink(missing_ok=True)


def item_of(data, item_id):
    if item_id not in data["items"]:
        raise Fail(f"no item {item_id}")
    return data["items"][item_id]


def checked(fields):
    for key, value in fields.items():
        if key not in FIELDS:
            raise Fail(f"unknown field {key!r}; known: {', '.join(FIELDS)}")
        if not isinstance(value, FIELDS[key]):
            raise Fail(f"{key} must be a {FIELDS[key].__name__}")
    return fields


def validate(item):
    if not item["title"].strip():
        raise Fail("title is empty")
    if item["kind"] not in ("question", "note"):
        raise Fail("kind is question or note")
    if item["urgency"] not in URGENCY:
        raise Fail(f"urgency is one of {', '.join(URGENCY)}")
    if item["kind"] == "note" and not (item["context"].strip() or item["links"]):
        raise Fail("a note needs its summary in context, or links")
    if item["approval"] and item["recommended"]:
        raise Fail("an approval carries no recommended option: the user must pick it")
    if item["recommended"] and item["recommended"] not in item["options"]:
        raise Fail("recommended must be one of options")


def read_stdin_json():
    try:
        return json.load(sys.stdin)
    except json.JSONDecodeError as e:
        raise Fail(f"stdin is not JSON: {e}")


def ring(store, what):
    """Tell the ask agent the queue changed. A gone ask agent is unregistered, so the ask tool works again."""
    agent = store.agent()
    if agent and agent["id"] == me():
        return
    if agent and send(agent["id"], f"[ask-queue] {what}. Run `next` when you are free."):
        return
    if agent and not is_live(agent["id"]):
        store.unregister()
    raise Fail("saved, but this project has no live ask agent: run `start` (skill://ask-agent)", 4)


def only_ask_agent(store):
    agent = store.agent()
    if not agent or agent["id"] != me():
        raise Fail("only the ask agent runs this; askers use add, update, withdraw and list")


def render(item_id, item):
    head = f"## {item_id} [{item['state']}] {item['title']}"
    lines = [head, f"kind: {item['kind']} · urgency: {item['urgency']} · from: {item['from_name'] or item['from'] or 'unknown'}"]
    if item["approval"]:
        lines.append("approval: explicit yes only, preselect nothing")
    for key in ("topic", "blocks", "context"):
        if item[key]:
            lines.append(f"{key}: {item[key]}")
    for option in item["options"]:
        lines.append(f"- {option}{'  (recommended)' if option == item['recommended'] else ''}")
    lines += [f"link: {link}" for link in item["links"]]
    for reply in item["replies"]:
        lines.append(f"user said ({reply['at']}, version {reply['rev']}): {reply['text']}")
    if item["state"] == "withdrawn":
        lines.append(f"withdrawn: {item['why']}")
    if item.get("undelivered"):
        lines.append("NOT DELIVERED: no live agent to send it to")
    return "\n".join(lines)


# ---------------------------------------------------------------- askers

def cmd_add(store, args):
    entries = read_stdin_json()
    entries = entries if isinstance(entries, list) else [entries]
    if not entries:
        raise Fail("nothing to add")
    ids = []
    with store.open() as data:
        for entry in entries:
            item = {"kind": "question", "title": "", "context": "", "options": [], "recommended": "",
                    "topic": "", "blocks": "", "urgency": "soon", "approval": False, "links": [],
                    **checked(entry), "from": me(), "from_name": store.caller_name, "state": "open", "rev": 1,
                    "replies": [], "why": "", "created": now()}
            validate(item)
            item_id = f"q{data['next']}"
            data["next"] += 1
            data["items"][item_id] = item
            ids.append(item_id)
    print(" ".join(ids))
    ring(store, f"added {', '.join(ids)}")


def cmd_update(store, args):
    changes = checked(read_stdin_json())
    with store.open() as data:
        item = item_of(data, args.id)
        if item["state"] in ("withdrawn", "seen"):
            raise Fail(f"{args.id} is {item['state']}: add a new one")
        item.update(changes)
        validate(item)
        item["rev"] += 1
        item["state"] = "open"
    print(f"{args.id} updated")
    ring(store, f"{args.id} changed")


def cmd_withdraw(store, args):
    with store.open() as data:
        item = item_of(data, args.id)
        if item["state"] not in WAITING | {"returned"}:
            raise Fail(f"{args.id} is already {item['state']}")
        item.update(state="withdrawn", why=args.why)
        asker, title = item["from"], item["title"]
    print(f"{args.id} withdrawn")
    if asker and asker != me():
        send(asker, f"[ask-queue] {args.id} \"{title}\" was withdrawn by another agent: {args.why}")
    ring(store, f"{args.id} withdrawn")


def cmd_list(store, args):
    with store.open() as data:
        items = dict(data["items"])
    shown = 0
    for item_id, item in items.items():
        if args.mine and item["from"] != me():
            continue
        if not (args.all or args.mine) and item["state"] not in WAITING | {"returned"} and not item.get("undelivered"):
            continue
        shown += 1
        print(render(item_id, item) + "\n")
    if not shown:
        print("nothing")


# ---------------------------------------------------------------- ask agent

def cmd_next(store, args):
    with store.open() as data:
        only_ask_agent(store)  # under the lock: `start` holds it until the agent is registered
        waiting = [(k, v) for k, v in data["items"].items() if v["state"] in WAITING]
    waiting.sort(key=lambda kv: (URGENCY.index(kv[1]["urgency"]), int(kv[0][1:])))
    print("\n\n".join(render(k, v) for k, v in waiting) or "nothing")


def cmd_asking(store, args):
    only_ask_agent(store)
    with store.open() as data:
        items = [(i, item_of(data, i)) for i in args.ids]
        gone = [i for i, item in items if item["state"] not in WAITING]
        if gone:
            raise Fail(f"no longer waiting: {', '.join(gone)}; run `next` again")
        for _, item in items:
            item.update(state="shown", shown_rev=item["rev"])
    print("marked on screen: " + " ".join(args.ids))


def cmd_answer(store, args):
    only_ask_agent(store)
    text = sys.stdin.read().strip()
    if not text:
        raise Fail("empty answer: silence is not an answer")
    with store.open() as data:
        item = item_of(data, args.id)
        if item["kind"] == "note":
            raise Fail(f"{args.id} is a note: use `seen`")
        if "shown_rev" not in item:
            raise Fail(f"{args.id} was never marked `asking`")
        if item["state"] not in WAITING | {"withdrawn"}:
            raise Fail(f"{args.id} is already {item['state']}")
        item["replies"].append({"at": now(), "rev": item["shown_rev"], "text": text})
        changed = item["state"] != "withdrawn" and item["rev"] != item["shown_rev"]
        withdrawn = item["state"] == "withdrawn"
        if not changed and not withdrawn:
            item["state"] = "returned" if args.question_back else "answered"
        asker, title = item["from"], item["title"]
    if changed:
        raise Fail(f"{args.id} changed while it was on screen; the answer is kept but not sent. "
                   "Run `next`, then ask the new version and show what the user said before.", 3)
    what = "The user asks back about" if args.question_back else "The user's answer to"
    note = " (you withdrew it; use the answer only if it still matters)" if withdrawn else ""
    message = f"[ask-queue] {what} {args.id} \"{title}\"{note}, word for word:\n{text}"
    if args.question_back:
        message += f"\nAnswer it with `update {args.id}`; that puts the question back on the queue."
    starter = (store.agent() or {}).get("started_by", "")
    if send(asker, message):
        print(f"{args.id} delivered to {asker}")
    elif starter != asker and send(starter, f"{message}\n(The agent that asked is gone; you started the ask agent.)"):
        print(f"{args.id} delivered to {starter}: the asker is gone")
    else:
        with store.open() as data:
            data["items"][args.id]["undelivered"] = True
        raise Fail(f"{args.id} saved, but no live agent to deliver it to; tell the user", 4)


def cmd_seen(store, args):
    only_ask_agent(store)
    with store.open() as data:
        for item_id in args.ids:
            item = item_of(data, item_id)
            if item["kind"] != "note":
                raise Fail(f"{item_id} is a question: it needs an answer")
            if item["state"] in WAITING:
                item["state"] = "seen"
    print("seen: " + " ".join(args.ids))


# ---------------------------------------------------------------- lifecycle

def write_config(cwd):
    """omp settings of the ask agent's folder only: messages wait for an open form, forms never time out."""
    path = Path(cwd) / ".omp" / "config.yml"
    path.parent.mkdir(exist_ok=True)
    existing = path.read_text() if path.exists() else ""
    kept, skipping = [], False
    for line in existing.splitlines():
        if line and not line[0].isspace() and not line.startswith("#"):
            skipping = line.split(":")[0] in ("interruptMode", "ask")
        if not skipping:
            kept.append(line)
    path.write_text("\n".join(kept + ["interruptMode: wait", "ask:", "  timeout: 0"]) + "\n")


def cmd_start(store, args):
    with store.open() as data:
        agent = store.agent()
        if agent and is_live(agent["id"]):
            print(f"already running: {agent['id']}")
            return
        main_checkout = git(store.cwd, "worktree", "list", "--porcelain").splitlines()[0].split(" ", 1)[1]
        project = Path(main_checkout).name
        slug = f"ask-agent-{time.strftime('%m%d-%H%M%S')}"
        # No PASEO_AGENT_ID: a child agent would report to the caller each time it waits for the user.
        env = {k: v for k, v in os.environ.items() if k not in ("PASEO_AGENT_ID", "PASEO_WORKSPACE_ID")}
        workspace = paseo_json("workspace", "create", "--isolation", "worktree", "--path", main_checkout,
                               "--mode", "branch-off", "--new-branch", slug, "--worktree-slug", slug,
                               "--title", f"Questions: {project}", env=env)
        write_config(workspace["cwd"])
        prompt = (f"You are the ask agent of {project}. Read {SKILL} and follow § Ask agent. "
                  f"The script is {Path(__file__).resolve()}. Start with `next`.")
        # Registered before its first `next`, which needs the registration: that call waits for this lock.
        run = paseo_json("run", prompt, "--no-wait", "--provider", args.provider, "--thinking", args.thinking,
                         "--mode", "full", "--workspace", workspace["workspaceId"],
                         "--title", f"[ask] {project}", "--label", "skills.role=ask", env=env)
        store.register({"id": run["agentId"], "workspace": workspace["workspaceId"], "cwd": workspace["cwd"],
                        "branch": slug, "started_by": me(), "started": now()})
        for item in data["items"].values():
            if item["state"] == "shown":
                item["state"] = "open"
    print(f"started {run['agentId']} in {workspace['cwd']}")


def cmd_stop(store, args):
    agent = store.agent()
    if not agent:
        print("not running")
        return
    store.unregister()
    if is_live(agent["id"]):
        paseo("agent", "archive", agent["id"], "--force")
    config = Path(agent["cwd"]) / ".omp" / "config.yml"
    if config.exists():
        tracked = subprocess.run(["git", "-C", agent["cwd"], "checkout", "--", ".omp/config.yml"], capture_output=True)
        if tracked.returncode:
            config.unlink()
    paseo("workspace", "archive", agent["workspace"])
    # -d refuses a branch with commits of its own, which is then worth keeping.
    subprocess.run(["git", "branch", "-d", agent["branch"]], cwd=store.cwd, capture_output=True)
    with store.open() as data:
        left = [k for k, v in data["items"].items() if v["state"] in WAITING]
    print("stopped" + (f"; still waiting: {' '.join(left)}" if left else ""))


def cmd_status(store, args):
    agent = store.agent()
    live = bool(agent) and is_live(agent["id"])
    print(f"ask agent: {agent['id'] if live else 'gone' if agent else 'not running'}")
    with store.open() as data:
        counts = {}
        for item in data["items"].values():
            counts[item["state"]] = counts.get(item["state"], 0) + 1
    print(" ".join(f"{k}={v}" for k, v in counts.items()) or "queue empty")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)

    def command(name, fn, help):
        p = sub.add_parser(name, help=help)
        p.set_defaults(fn=fn)
        return p

    command("add", cmd_add, f"JSON object or list on stdin; fields: {', '.join(FIELDS)}")
    command("update", cmd_update, "changed fields as JSON on stdin; reopens the question").add_argument("id")
    p = command("withdraw", cmd_withdraw, "the question is outdated")
    p.add_argument("id")
    p.add_argument("--why", required=True)
    p = command("list", cmd_list, "waiting items; --mine: everything you asked, with answers")
    p.add_argument("--mine", action="store_true")
    p.add_argument("--all", action="store_true")
    p = command("start", cmd_start, "create the project's ask agent (no-op when it runs)")
    p.add_argument("--provider", required=True, help="provider/model from effort-mapping.md")
    p.add_argument("--thinking", default="medium")
    command("stop", cmd_stop, "archive the ask agent; the ask tool works again")
    command("status", cmd_status, "is it running, and item counts")
    command("next", cmd_next, "ask agent: waiting items, most urgent first")
    command("asking", cmd_asking, "ask agent: these go on screen now").add_argument("ids", nargs="+")
    p = command("answer", cmd_answer, "ask agent: the user's words on stdin; saved and delivered")
    p.add_argument("id")
    p.add_argument("--question-back", action="store_true", help="the user asked something instead of answering")
    command("seen", cmd_seen, "ask agent: these notes were shown").add_argument("ids", nargs="+")
    args = parser.parse_args()
    try:
        args.fn(Store(), args)
    except Fail as e:
        print(f"error: {e}", file=sys.stderr)
        return e.code
    return 0


if __name__ == "__main__":
    sys.exit(main())
