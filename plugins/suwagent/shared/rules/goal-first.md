# Goal first

How every suwagent page opens: with what the work is for and what it cannot change, before how it is done.
The reasoning behind it is `hooks/context/first-principles.md`; where the part sits on each kind is in its skeleton.

- **The first part names the goal as an outcome for the user**, in one sentence, never the means ("w kilka
  minut wiesz, czy teza stoi", not "dodać feed newsów"). Everything below is judged against it.
- **Then what is fixed, at most 3 leads, each with where it comes from** in the grey note: a measurement,
  the documentation of the installed version, a contract someone depends on, the owner's decision. A habit
  or an idea is not fixed: it goes below as a choice, or nowhere.
- **What was removed is one grey line** ("Usunięte: …, bo …"), only when a requirement, a step or a part
  was questioned and dropped. The reader sees what did not survive, not only what did.
- **How comes after**, built from the fixed points: the approach, the variants, the criteria, the changes.
- **The usual way appears once, where options are weighed**, one line, and only when the page departs
  from it: what it is and why it loses here. When the page matches it, nothing is said.
- **A recap judges the goal**: reached, closer or not closer, with what shows it, and each fixed rule or
  decision as held or broken. The work is measured by what it was for, not by how much was done.
- **A PR proof judges its goal too, and stays high-level**: its task part is the goal and the fixed points the change
  touches (at most 3, one sentence each), and its result opens with whether the goal is reached and the fixed points
  held, the same verdict as a mark under the title. No files, no code.
- **Short, never a form.** A fixed point nobody would miss is left out, and a part with nothing in it
  follows `linear-page.md`.
