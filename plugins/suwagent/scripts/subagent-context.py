#!/usr/bin/env python3
"""SubagentStart hook: gives every subagent the owner's standing rules, which reach it no other way
(a subagent sees its brief and CLAUDE.md, not what the SessionStart hook printed)."""
import json
from pathlib import Path

plugin = Path(__file__).resolve().parent.parent
context = plugin / "hooks" / "context"
rules = (context / "worker.md").read_text(encoding="utf-8").replace("{dir}", context.as_posix())
rules = rules.replace("{rules}", (plugin / "shared" / "rules").as_posix())
print(json.dumps({"hookSpecificOutput": {"hookEventName": "SubagentStart", "additionalContext": rules}}))
