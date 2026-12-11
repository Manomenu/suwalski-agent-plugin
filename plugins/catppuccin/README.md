# Catppuccin

[Catppuccin](https://catppuccin.com) for Claude: in the Claude Desktop Code tab the mod paints the app with Mocha when the app is dark and Latte when it is light, and the Claude Code terminal gets two themes, `catppuccin-mocha` and `catppuccin-latte`, to pick in `/theme`.

It uses only the official ways to restyle Claude (a mod's theme and a plugin's themes), so it survives app updates and changes no file of the app.

## Install

In a Claude Code terminal session:

```
/plugin marketplace add Manomenu/suwalski-agent-plugin
/plugin install catppuccin@suwalski-agent-plugin
```

In Claude Desktop: click **+** next to the prompt box, then **Plugins**, add the marketplace `Manomenu/suwalski-agent-plugin`, then add **catppuccin**.

The built-in terminal pane of Desktop takes its background from the theme, but its 16 ANSI colours are fixed: to match a Catppuccin terminal, give your shell prompt and `ls` exact 24-bit colours.
