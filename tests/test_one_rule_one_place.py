"""A rule of the method is stated in one plugin file; the others point to it. Each rule has one distinctive phrase
that must occur in exactly its source file."""
import unittest
from pathlib import Path

PLUGIN = Path(__file__).resolve().parent.parent / "plugins" / "suwagent"
CONTEXT = "hooks/context/"
PAGE_RULES = "shared/rules/"
RULES = {
    "which pages are committed and which are gitignored": ("Only the final spec and the roadmap are committed", CONTEXT + "method.md"),
    "the agent never runs the full gate": ("An agent never runs the full gate itself", CONTEXT + "method.md"),
    "do not offer again after a no": ("don't offer it again for that task", CONTEXT + "visual-workflow.md"),
    "first principles over the usual way": ("which wins only on its merits", CONTEXT + "working-with-user.md"),
    "the order of improving anything": ("Never automate, speed up or polish a step before asking whether it should exist", CONTEXT + "first-principles.md"),
    "a test must be able to fail": ("Judge it against two imagined edits", CONTEXT + "engineering.md"),
    "what proves a finding": ("A `blocker` needs `ran`", "agents/reviewer.md"),
    "promise only what matters": ("a promise nobody would mind seeing broken is written nowhere", CONTEXT + "method.md"),
    "a spec and its testing are as light as they can be": ("A spec is as light as it can be, and so is its testing", CONTEXT + "method.md"),
    "a flaky test is a broken test": ("A flaky test is a broken test", CONTEXT + "method.md"),
    "the aim of the engineering rules": ("The aim is less code, and better code", CONTEXT + "engineering.md"),
    "use the project's tools before building one": ("Use the project's tools before building one", CONTEXT + "engineering.md"),
    "when a helper enters the project": ("A helper enters the project only when the next task would use it too", CONTEXT + "engineering.md"),
    "recordings come only from the project's recorder": ("Only from the project's own recorder", "skills/pr-proof/SKILL.md"),
    "the three-circle status line": ("🟢 <what is done> when the requested work is finished", CONTEXT + "quick-recap.md"),
    "a list item opens with a short bold lead": ("a bold lead of at most 12 words", PAGE_RULES + "light-text.md"),
    "the state marks answer one question": ("does anything wait on me", PAGE_RULES + "linear-page.md"),
    "every change gets a before/after picture": ("gets a before/after picture of what it is about", PAGE_RULES + "show-it.md"),
    "a spec shows no screens": ("A spec shows no screens", PAGE_RULES + "show-it.md"),
    "a picture is never shrunk": ("keeps the page's text size: a wide one stacks", PAGE_RULES + "show-it.md"),
    "a pull request is kept until merged": ("keeps the pull request until merged", CONTEXT + "workflow-map.md"),
    "fixes without a proof are opted in per repository": ("Fixes merge without a PR proof", CONTEXT + "workflow-map.md"),
    "a page opens with its goal": ("The first part names the goal as an outcome for the user", PAGE_RULES + "goal-first.md"),
    "a recap judges the goal": ("A recap judges the goal", PAGE_RULES + "goal-first.md"),
    "the answer stays in chat": ("Do not rewrite the page to hold the answer", PAGE_RULES + "details-on-request.md"),
    "a checked rule reaches the agent before the change": ("by the shortest channel", CONTEXT + "method.md"),
    "when to clean up": ("the ski-rental rule", CONTEXT + "method.md"),
    "an agent's requirement is a proposal": ("limits nothing until the owner approves it with a reason", CONTEXT + "first-principles.md"),
    "a small known problem is copied": ("A small, known problem: copy.", CONTEXT + "first-principles.md"),
    "an agent's requirement is tagged on a page": ("until the owner approves it with a reason, and limits nothing until then", PAGE_RULES + "goal-first.md"),
    "a visible change before a block": ("Before adding a block", CONTEXT + "first-principles.md"),
    "a reworded criterion with an unchanged test": ("while its tests did not", "agents/reviewer.md"),
    "the bigger version is offered in one line": ("A bigger goal, never a bigger pull request", CONTEXT + "think-bigger.md"),
    "an optimisation has a number and an end": ("choose one number, say why it matters and at what value you stop", CONTEXT + "workflow-map.md"),
    "the threat page comes with the first login or deployment": ("The first task on login, accounts or a deployment also writes", CONTEXT + "engineering.md"),
    "when an explanatory film is offered": ("An explanatory film is offered only when all three hold", PAGE_RULES + "details-on-request.md"),
    "a mistake that got past the review is kept": ("A mistake that got past the review is kept", "skills/agent-review/SKILL.md"),
    "a number stands next to its comparison": ("Every number stands next to what it is compared with", PAGE_RULES + "show-it.md"),
}
TEXT_SUFFIXES = {".md", ".json", ".sh", ".py", ".html"}


def files_containing(phrase):
    found = []
    for path in sorted(PLUGIN.rglob("*")):
        if path.is_file() and path.suffix in TEXT_SUFFIXES and "__pycache__" not in path.parts:
            if phrase in path.read_text(encoding="utf-8", errors="replace"):
                found.append(path.relative_to(PLUGIN).as_posix())
    return found


class OneRuleOnePlace(unittest.TestCase):
    def test_each_rule_is_stated_in_exactly_its_source_file(self):
        for rule, (phrase, source) in RULES.items():
            with self.subTest(rule=rule):
                self.assertEqual([source], files_containing(phrase),
                                 f'"{phrase}" ({rule}) must occur only in {source}; point to it from the others')


if __name__ == "__main__":
    unittest.main()
