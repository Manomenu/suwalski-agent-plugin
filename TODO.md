# TODO

- What a change costs in dollars. Next to the time, the suwgate dashboard says what one pull request costs and which stage costs
  the most: a faster process can still be a dearer one. To settle: where honest amounts come from (the cost Claude Code's own
  telemetry reports, not a conversion from tokens), and whether to count per pull request or per stage.
- A benchmark with the plugins and without. An agent does the same set of tasks with suwgate and suwagent and without them, and we
  compare the time, the cost, the rounds of shipping and the mistakes that reached master, so we know the plugins pay off instead
  of assuming it. To settle: which tasks belong to the set, and where the mistakes on master are read from.
