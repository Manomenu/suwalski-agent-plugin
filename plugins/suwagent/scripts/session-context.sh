#!/bin/sh
# SessionStart hook: prints the user's working agreement, which Claude Code adds to the context.
# The first part is always on; each other part has its own switch in /plugin → suwagent → Configure.
# The method, the first-principles procedure and the engineering rules are not printed (hook output is capped at 10,000
# characters): the hook names each file and the agent reads it when a task needs it.
dir="$(cd "$(dirname "$0")/../hooks/context" && pwd)"
part() { [ "$1" = "false" ] || { cat "$dir/$2"; echo; }; }
# The workflow map opens the context, before anything about pages or skills.
[ "${CLAUDE_PLUGIN_OPTION_SUGGEST_VISUAL_DOCS:-true}" = "false" ] || part true workflow-map.md
part true working-with-user.md
echo "How to reason from first principles is in $dir/first-principles.md (read it before proposing an approach); how to write code (less of it, and better) is in engineering.md beside it (read it before writing or changing code)."
echo "Before writing any visual page, read the rule files in $(cd "$dir/../../shared/rules" && pwd)/ (how every page reads; a page skill adds only its own parts)."
if [ "${CLAUDE_PLUGIN_OPTION_SUGGEST_VISUAL_DOCS:-true}" != "false" ]; then
    echo "The method is described in $dir/method.md (read it before writing a spec or reviewing a change; it says which pages are committed)."
    part true visual-workflow.md
fi
part "${CLAUDE_PLUGIN_OPTION_THINK_BIGGER:-true}" think-bigger.md
part "${CLAUDE_PLUGIN_OPTION_QUICK_RECAP:-true}" quick-recap.md
part "${CLAUDE_PLUGIN_OPTION_MANDATORY_DOCS:-true}" mandatory-docs.md
