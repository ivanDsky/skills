import json
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import omp_sessions as om  # noqa: E402

T = lambda h: f"2026-12-19T{h:02d}:00:00Z"
UTC = lambda h: datetime(2026, 12, 19, h, tzinfo=timezone.utc)


def assistant(h, cost):
    return {"type": "message", "timestamp": T(h),
            "message": {"role": "assistant", "provider": "p", "model": "m", "stopReason": "stop",
                        "content": [{"type": "text", "text": "ok"}], "usage": {"cost": {"total": cost}}}}


def write(path, entries):
    path.write_text("\n".join(json.dumps(e) for e in entries) + "\n")


def test_window_counts_only_entries_inside(tmp_path):
    entries = [{"type": "session", "id": "s", "timestamp": T(1)}, assistant(2, 1.0), assistant(10, 2.0),
               {"type": "compaction", "timestamp": T(3)}, {"type": "compaction", "timestamp": T(11)}]
    head, sliced = om.window_slice(entries, UTC(9), UTC(12))
    m = om.session_metrics(sliced, head)
    assert m["cost"]["total"] == 2.0
    assert m["compactions"] == 1
    assert m["start"].startswith("2026-12-19T10:00")


def test_window_around_whole_transcript_is_untouched():
    entries = [{"type": "session", "id": "s", "timestamp": T(5)}, assistant(6, 1.0)]
    head, sliced = om.window_slice(entries, UTC(0), UTC(23))
    assert head is None and sliced is entries


def test_collect_includes_self_unless_until_given(tmp_path):
    proj = tmp_path / "-p"
    proj.mkdir()
    skill = {"type": "custom_message", "customType": "skill-prompt", "timestamp": T(6),
             "details": {"name": "skill-doctor"}}
    write(proj / "2026-12-19T05-00-00-000Z_aaaaaaaa.jsonl",
          [{"type": "session", "id": "s", "timestamp": T(5), "cwd": "/p"}, skill, assistant(7, 1.0)])
    base = ["collect", "--root", str(tmp_path), "--project=-p", "--since", T(0)]
    assert om.main(base + ["--out", str(tmp_path / "a")]) == 0
    assert om.main(base + ["--until", T(23), "--out", str(tmp_path / "b")]) == 3
    assert om.main(base + ["--until", T(23), "--include-self", "--out", str(tmp_path / "c")]) == 0


def test_user_turns_drops_notices_and_keeps_ask_answers(tmp_path):
    proj = tmp_path / "-p"
    proj.mkdir()
    user = lambda h, text: {"type": "message", "timestamp": T(h), "message": {"role": "user", "content": text}}
    ask = {"type": "message", "timestamp": T(7), "message": {"role": "assistant", "content": [
        {"type": "toolCall", "id": "c1", "name": "ask", "arguments": {"html": "<p>Which one?</p>"}}]}}
    answer = {"type": "message", "timestamp": T(8), "message": {
        "role": "toolResult", "toolCallId": "c1", "content": [{"type": "text", "text": "option b"}]}}
    write(proj / "2026-12-19T05-00-00-000Z_aaaaaaaa.jsonl", [
        {"type": "session", "id": "s", "timestamp": T(5), "cwd": "/p"},
        user(6, "this feels laggy"), user(6, "Agent abc (x) finished.\n\n<agent-response>done"),
        user(6, "todo-row (#2) round 3 done"), ask, answer, user(20, "outside the window")])
    out = tmp_path / "run"
    base = ["--root", str(tmp_path), "--project=-p"]
    assert om.main(["collect", *base, "--since", T(0), "--until", T(12), "--include-self", "--out", str(out)]) == 0
    assert om.main(["user-turns", str(out)]) == 0
    text = (out / "user_turns.md").read_text()
    assert "this feels laggy" in text and "Q: Which one?" in text and "A: option b" in text
    assert "finished" not in text and "round 3 done" not in text and "outside the window" not in text
