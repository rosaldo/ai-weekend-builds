#!/usr/bin/env python3
"""The flight recorder: one JSON line per agent event.

An agent runs this on every event and passes the event as JSON on stdin. The
line lands in sessions/<session-id>.jsonl next to this file. Standard library
only, no network.

A recorder must never crash the plane, so every error is swallowed into
sessions/errors.log and the exit code is always 0. It also prints nothing,
because what a prompt hook prints is added to the model's context.
"""
import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

SESSIONS = Path(__file__).resolve().parent / "sessions"
INPUT_CHARS = 400       # how much of each tool input to keep
RESULT_CHARS = 800      # how much of each result to keep, 0 keeps only its size
TAIL_BYTES = 2_000_000  # how far back to look in the transcript for the context size

# A last line of defense for keys that show up in commands and output. It cannot
# catch everything, so treat every recording as private.
SECRETS = re.compile(
    r"(sk-[\w-]{12,}|gh[pousr]_\w{20,}|github_pat_\w{20,}|AKIA[0-9A-Z]{16}|xox[abp]-[\w-]{10,}"
    r"|(?i:bearer\s+)[\w.~+/-]{16,}"
    r"|(?i:\b\w*(?:password|passwd|secret|token|api_?key)\w*[\"']?\s*[=:]\s*)[^\s,}]{6,})")


def clip(text, limit):
    text = SECRETS.sub("[hidden]", text)
    return text if len(text) <= limit else text[:limit] + f" ... ({len(text)} characters)"


def as_text(value):
    return value if isinstance(value, str) else json.dumps(value, ensure_ascii=False)


def summarize(tool_input):
    """The one field that says what the call was for, or the whole input when there is none."""
    if isinstance(tool_input, dict):
        for key in ("command", "file_path", "notebook_path", "pattern", "url", "query", "prompt"):
            if tool_input.get(key):
                text = as_text(tool_input[key])
                if tool_input.get("old_string") is not None:
                    text += (f"\nreplace: {tool_input['old_string']}"
                             f"\nwith: {tool_input.get('new_string', '')}")
                elif key == "pattern" and tool_input.get("path"):
                    text += f"\nin: {tool_input['path']}"
                return clip(text, INPUT_CHARS)
    return clip(as_text(tool_input), INPUT_CHARS)


def files_touched(tool_input, cwd):
    """Files the tool named. A shell command can touch files that nobody names here."""
    found = []
    if isinstance(tool_input, dict):
        for key in ("file_path", "notebook_path", "path"):
            value = tool_input.get(key)
            if isinstance(value, str) and value:
                if cwd and os.path.isabs(value):
                    short = os.path.relpath(value, cwd)
                    value = value if short.startswith("..") else short
                found.append(value)
    return found


def context_size(event):
    """Tokens in the model's context, or None.

    Hooks are not told this number. Claude Code's transcript has carried it in
    each reply's usage block, but that format is internal and can change, so a
    miss here is normal and the viewer copes with it.
    """
    if isinstance(event.get("context_tokens"), int):    # other agents can pass it in
        return event["context_tokens"]
    path = event.get("transcript_path")
    if not path or event.get("agent_id") or not os.path.isfile(path):
        return None
    with open(path, "rb") as handle:
        handle.seek(max(0, os.path.getsize(path) - TAIL_BYTES))
        lines = handle.read().splitlines()
    for line in reversed(lines):
        if b'"usage"' not in line:
            continue
        try:
            row = json.loads(line)
        except ValueError:
            continue
        if not isinstance(row, dict) or row.get("isSidechain"):
            continue
        message = row.get("message")
        usage = message.get("usage") if isinstance(message, dict) else None
        if isinstance(usage, dict):
            return sum(usage.get(key) or 0 for key in (
                "input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens")) or None
    return None


def build_row(event):
    name = event.get("hook_event_name", "unknown")
    row = {"ts": datetime.now(timezone.utc).isoformat(timespec="milliseconds"), "event": name}
    if event.get("agent_id"):
        row["agent"] = event["agent_id"]

    if name == "UserPromptSubmit":
        row["input"] = clip(as_text(event.get("prompt", "")), RESULT_CHARS or INPUT_CHARS)
    elif name == "Stop":
        row["result"] = clip(as_text(event.get("last_assistant_message") or ""), RESULT_CHARS)
    else:
        tool_input = event.get("tool_input", {})
        row["tool"] = event.get("tool_name", "unknown")
        row["call"] = event.get("tool_use_id")
        row["input"] = summarize(tool_input)
        row["files"] = files_touched(tool_input, event.get("cwd"))
        if name in ("PostToolUse", "PostToolUseFailure"):
            failed = name == "PostToolUseFailure"
            result = as_text(event.get("error" if failed else "tool_response") or "")
            row["ok"] = not failed
            row["result_size"] = len(result)
            if RESULT_CHARS:
                row["result"] = clip(result, RESULT_CHARS)

    row["context"] = context_size(event)
    return row


def main():
    try:
        event = json.load(sys.stdin)
        session = re.sub(r"[^\w-]", "_", str(event.get("session_id") or "unknown"))
        SESSIONS.mkdir(parents=True, exist_ok=True)
        line = json.dumps(build_row(event), ensure_ascii=False) + "\n"
        # Tool calls can run in parallel. One write in append mode keeps lines whole.
        out = os.open(SESSIONS / f"{session}.jsonl", os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o600)
        try:
            os.write(out, line.encode("utf-8", "replace"))
        finally:
            os.close(out)
    except Exception as error:
        try:
            SESSIONS.mkdir(parents=True, exist_ok=True)
            with open(SESSIONS / "errors.log", "a", encoding="utf-8") as log:
                log.write(f"{datetime.now().isoformat()} {type(error).__name__}: {error}\n")
        except OSError:
            pass


if __name__ == "__main__":
    main()
