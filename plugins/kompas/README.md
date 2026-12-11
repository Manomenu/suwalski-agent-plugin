# Kompas

A goal compass in the band above the prompt of Claude Code and the Claude Desktop Code tab. Collapsed, it is two lines: the main goal of the project folder, and the most urgent thing that waits on you. Expanded, it shows every goal with what is fixed under it, and everything that waits on you across all your sessions on this machine.

It follows first-principles work: a goal is an outcome for you, never a task, and only what is essential goes into it. Under each goal, what is fixed has a kind and a source:

- **fact**: measured, or in current documentation;
- **constraint**: a limit from outside (a law, a contract, the platform);
- **decision**: your choice that still stands;
- **requirement**: what the result must do, with an owner and a reason.

Claude keeps the goals and the waiting list current with two tools of the mod, sets an obvious goal without asking, and removes a goal as soon as it is reached. A red dot means Claude stopped and waits for your decision; a yellow one means it is your move and nothing is blocked. The goals of a folder are shared by every session in it; `/compass` prints them. When a new red item appears in any session, a soft chime rings once, in one session only.

## Install

In a Claude Code terminal session:

```
/plugin marketplace add Manomenu/suwalski-agent-plugin
/plugin install kompas@suwalski-agent-plugin
```

In Claude Desktop: click **+** next to the prompt box, then **Plugins**, add the marketplace `Manomenu/suwalski-agent-plugin`, then add **kompas**. Installed at the user scope from a terminal, it also loads in the Desktop Code tab.

It draws in local sessions only: in cloud sessions a mod is not guaranteed to draw.
