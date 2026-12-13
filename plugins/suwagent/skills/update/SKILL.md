---
name: update
description: Update the installed suwagent plugin to the latest version on GitHub by running the Claude Code plugin update commands, and say what the user has to do for this session to use it. Start it only when the user explicitly asks for it (by name or by plain words), never on your own initiative.
allowed-tools:
  - Bash(claude plugin list)
  - Bash(claude plugin marketplace update suwalski-agent-plugin)
  - Bash(claude plugin update suwagent@suwalski-agent-plugin)
---

# Update suwagent

The installed copy of the plugin is cached and changes only when it is updated. Refresh the
marketplace (`claude plugin marketplace update suwalski-agent-plugin`), then update the plugin
(`claude plugin update suwagent@suwalski-agent-plugin`; it finds its scope itself). `claude plugin list`
before and after gives the version (the `Version:` line under `suwagent@suwalski-agent-plugin`).
Claude Code docs: "Plugin commands reference".

If a command fails, show its error and stop. Typical causes: no network or no access to
GitHub, or the plugin installed under another name (then `claude plugin list` shows the
right `name@marketplace`; use it).

Report the version before and after, or that it was already the latest.
If it changed, tell the user to run **`/reload-plugins`** (or start a new session) to load
it in this session: the skill can't run that command itself. Mention once that
`/plugin` → **Marketplaces** → `suwalski-agent-plugin` → **Enable auto-update** makes this
automatic.
