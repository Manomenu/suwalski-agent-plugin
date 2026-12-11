import { atom, read, update } from 'claude-code'
import type { EngineInterface, Register } from 'claude-code'

import { readGoals, readWaiting, writeGoals, writeWaiting, type Goal, type Item, type Kind, type Mark } from './data'
import { ICONS, type IconName } from './icons'
import { EM_PER_COLUMN, INDENT_EM, lines } from './measure'

const SET_GOALS = 'set_goals'
const SET_WAITING = 'set_waiting'
// The red items already rung for, shared by every session, so a new one rings once and in one session only.
const RUNG = 'rung'
const CHIME = 'sounds/waiting.wav'

const isOpen = atom({ plugin: 'kompas', key: 'isOpen' } as const, false)
const openGoal = atom({ plugin: 'kompas', key: 'goal' } as const, 0)
const itemPage = atom({ plugin: 'kompas', key: 'page' } as const, 0)
const goalPage = atom({ plugin: 'kompas', key: 'goalPage' } as const, 0)
// Bumped by a timer so the band picks up what other sessions wrote to the store.
const tick = atom({ plugin: 'kompas', key: 'tick' } as const, 0)

const GUIDE = `## Goal compass (kompas)
A band above the prompt shows this project folder's goals with their hard constraints, and what waits on the user across all their sessions. Keep both true; they replace any status mark at the end of a reply, so never end a reply with 🟢, 🟡 or 🔴.

Goals: call ${'mcp__kompas__' + SET_GOALS} with the whole list, the main goal first. Keeping them current is your job, not the user's.
- A goal is an outcome for the user, never a task. When the work makes a goal or a constraint obvious, set it without asking; ask only when it is unclear whether something is a goal or a constraint.
- When a goal is reached, remove it at once: reached goals are behind the user and never stay on the list. With no goal left and new work starting, set the next one.
- Only what is essential goes into a goal; say plainly what you leave out as nice to have.
- Under each goal list what is fixed, each with its kind and source: fact (measured, or in current documentation; checked, never remembered), constraint (a limit from outside: a law, a contract, the platform), decision (the user's choice that still stands), requirement (what the result must do; it needs an owner and a reason, else ask about it instead of listing it). A habit or "how it is usually done" is none of these: question it instead of listing it.
- Before acting against a constraint, name it and wait for the user's decision.

Waiting: at the end of every turn, call ${'mcp__kompas__' + SET_WAITING} with what now waits on the user in this session, or an empty list.
- blocked: you stopped and wait for the user's decision. yours: the user's move, nothing is blocked. Your own work in progress is never listed.
- Each item starts with a verb, in the language of this conversation. "where" is a short name of this session's work, as a session title reads.`

const GOALS_SCHEMA = {
  type: 'object',
  properties: {
    goals: {
      type: 'array',
      description: 'All goals of this project folder, the main goal first. An empty list clears them.',
      items: {
        type: 'object',
        properties: {
          goal: { type: 'string', description: 'The outcome for the user, one short sentence.' },
          fixed: {
            type: 'array',
            items: {
              type: 'object',
              properties: {
                kind: { type: 'string', enum: ['fact', 'constraint', 'decision', 'requirement'] },
                text: { type: 'string', description: 'What is fixed, in a few words.' },
                source: { type: 'string', description: 'Where it comes from: measurement, docs, contract or the user\'s decision.' },
              },
              required: ['kind', 'text', 'source'],
            },
          },
        },
        required: ['goal', 'fixed'],
      },
    },
  },
  required: ['goals'],
}

const WAITING_SCHEMA = {
  type: 'object',
  properties: {
    where: { type: 'string', description: 'Short name of this session\'s work, as a session title reads.' },
    items: {
      type: 'array',
      description: 'Everything that now waits on the user in this session; empty when nothing does.',
      items: {
        type: 'object',
        properties: {
          mark: { type: 'string', enum: ['blocked', 'yours'] },
          what: { type: 'string', description: 'What the user does, starting with a verb.' },
        },
        required: ['mark', 'what'],
      },
    },
  },
  required: ['where', 'items'],
}

// Splits entries into pages of at most `rows` lines; a list that fits whole gets one page and no arrows.
const paginate = (heights: number[], rows: number) => {
  if (heights.reduce((sum, h) => sum + h, 0) <= rows) {
    return [heights.map((_, i) => i)]
  }
  const pages: number[][] = [[]]
  let used = 0
  heights.forEach((h, i) => {
    if (used + h > rows - 1 && pages[pages.length - 1].length > 0) {
      pages.push([])
      used = 0
    }
    pages[pages.length - 1].push(i)
    used += h
  })
  return pages
}

const describeGoals = (goals: Goal[]) =>
  goals.length === 0
    ? 'No goal set for this folder.'
    : goals.map(g => [`🎯 ${g.goal}`, ...g.fixed.map(f => `   ${f.kind ?? 'constraint'}: ${f.text} · ${f.source}`)].join('\n')).join('\n')

// Rings once when a new red item appears in any session. The rung list is written only if no other
// session wrote it since this one read it, so of all the sessions that see the item, one rings.
async function chimeForNew($: EngineInterface) {
  const red = (await readWaiting($)).filter(item => item.mark === 'blocked').map(item => `${item.where}|${item.what}|${item.since}`)
  const held = await $.store.get(RUNG, { isVersioned: true })
  const rung = (held.value as string[] | undefined) ?? []
  const isNew = red.some(id => !rung.includes(id))
  if (!isNew && red.length === rung.length) {
    return
  }
  const saved = await $.store.set(RUNG, red, { ifVersion: held.version })
  if (isNew && saved.isSet) {
    $.ui.log('kompas: a new red item, ringing')
    // A mod's clip resolves whether or not it was heard, and Claude Desktop on Linux may play nothing,
    // so the system player goes first where there is one; elsewhere (macOS) the engine plays the clip.
    const played = await $.process
      .run(['paplay', `${$.plugin.root}/${CHIME}`], { timeoutMs: 5000 })
      .then(result => result.exitCode === 0)
      .catch(() => false)
    if (!played) {
      await $.audio.play({ asset: CHIME }, { gain: 0.8 }).catch((error: unknown) => $.ui.log(`kompas: chime not played: ${String(error)}`))
    }
  }
}

export const register: Register = on => {
  let loggedColumns = -1

  on('session.start', async ($, e, next) => {
    await $.tool.register({
      name: SET_GOALS,
      title: 'Set goals',
      description: 'Set the goals of this project folder shown in the goal compass above the prompt, each with its hard constraints and their sources. Replaces the whole list.',
      inputSchema: GOALS_SCHEMA,
      isDeferred: false,
    })
    await $.tool.register({
      name: SET_WAITING,
      title: 'Set what waits on the user',
      description: 'Set what waits on the user in this session, shown in the goal compass above the prompt. Replaces this session\'s list; call it at the end of every turn.',
      inputSchema: WAITING_SCHEMA,
      isDeferred: false,
    })
    await $.command.register({ name: 'compass', description: 'Show the goals and hard constraints of this folder' })
    $.clock.every(5000, () => {
      void update($, tick, n => n + 1)
      void chimeForNew($)
    })
    return next(e)
  })

  on('prompt.compose', async ($, e, next) => {
    const composed = await next(e)
    return { sections: [...composed.sections, { id: 'kompas:guide', text: GUIDE, scope: 'session' }] }
  })

  on('tool.run', { tool: `mcp__kompas__${SET_GOALS}` }, async ($, e) => {
    const goals = (e as unknown as { goals: Goal[] }).goals
    await writeGoals($, await $.session.root(), goals)
    await update($, openGoal, () => 0)
    await update($, tick, n => n + 1)
    return { result: `Saved ${goals.length} goals.` }
  })

  on('tool.run', { tool: `mcp__kompas__${SET_WAITING}` }, async ($, e) => {
    const input = e as unknown as { where: string; items: { mark: Mark; what: string }[] }
    await writeWaiting($, await $.session.id(), input.where, input.items)
    await update($, tick, n => n + 1)
    return { result: `Saved ${input.items.length} waiting items.` }
  })

  on('command.run', { command: 'compass' }, async $ => ({
    text: `${describeGoals(await readGoals($, await $.session.root()))}\n\nTo change them, tell Claude what to change.`,
  }))

  on('ui.render', { component: 'AbovePrompt' }, async ($, e, next) => {
    if (e.props.hasSurvey) {
      return next(e)
    }
    await read($, tick)
    const { Box, Button, Svg, Text } = $.ui.resolve(e)
    const GOALS = await readGoals($, await $.session.root())
    const ON_ME = await readWaiting($)
    const open = await read($, isOpen)
    const goalAt = Math.max(0, Math.min(await read($, openGoal), GOALS.length - 1))
    const blocked = ON_ME.filter(item => item.mark === 'blocked').length
    const yours = ON_ME.length - blocked
    const toggle = () => update($, isOpen, value => !value)

    const icon = (name: IconName, alt: string) => <Svg source={ICONS[name]} alt={alt} width={18} height={18} />
    const markIcon = (item: Item) => (item.mark === 'blocked' ? icon('blocked', 'blocked') : icon('yours', 'your move'))
    const line = (lead: JSX.Element, body: JSX.Element) => (
      <Box columnGap={1} alignItems="flex-start">
        {lead}
        <Box flexGrow={1} flexShrink={1}>{body}</Box>
      </Box>
    )
    const counters = (
      <Box columnGap={1} alignItems="center">
        {icon('blocked', 'blocked')}<Text dimColor>{blocked}</Text>{icon('yours', 'your move')}<Text dimColor>{yours}</Text>
      </Box>
    )
    // The toggle sits in the bottom-right corner in both states, so it never moves.
    // The band grows upward from the prompt, so the arrow points the way it will move: up to expand, down to collapse.
    const corner = (
      <Box position="absolute" bottom={0} right={0}>
        {/* A card with no chrome: a desktop draws only its own Box, so the arrow alone, one line high. */}
        <Button key="toggle" plain label={open ? 'Collapse' : 'Expand'} onPress={toggle}>
          <Box paddingX={1}>
            <Text bold>{open ? '▾' : '▴'}</Text>
          </Box>
        </Button>
      </Box>
    )
    // Page arrows, kept in session state so collapsing and expanding does not reset them.
    const arrows = (name: string, page: number, count: number, turn: (step: number) => void) =>
      count > 1 && (
        <Box columnGap={1} alignItems="center">
          <Button key={`${name}-prev`} plain dimColor={page === 0} label="‹" onPress={() => turn(-1)} />
          <Text dimColor>{page + 1}/{count}</Text>
          <Button key={`${name}-next`} plain dimColor={page === count - 1} label="›" onPress={() => turn(1)} />
        </Box>
      )

    if (!open) {
      const main = GOALS[goalAt]
      const [top] = ON_ME
      // Two lines and no more: the counters sit right of the goal, the toggle right of the top item.
      return (
        <Box position="relative" flexDirection="column" paddingRight={10}>
          {line(
            icon(main ? 'goal' : 'goalIdle', 'goal'),
            main ? <Text><Text bold>{main.goal}</Text>{GOALS.length > 1 && <Text dimColor> +{GOALS.length - 1}</Text>}</Text> : <Text dimColor>?</Text>,
          )}
          {top ? line(markIcon(top), <Text><Text bold>{top.what}</Text><Text dimColor> · {top.where}</Text></Text>) : <Text> </Text>}
          <Box position="absolute" top={0} right={0}>{counters}</Box>
          {corner}
        </Box>
      )
    }

    // Entries wrap; each page takes as many as fit, by an estimate of how many lines each wraps to.
    const rows = Math.max(4, e.props.maxRows)
    const room = e.props.bodyColumns * EM_PER_COLUMN - 0.1
    if (e.props.bodyColumns !== loggedColumns) {
      loggedColumns = e.props.bodyColumns
      $.ui.log(`kompas: ${rows} rows, ${loggedColumns} columns`)
    }
    const wrap = (text: string, indent = 0) => lines(text, room - (indent ? INDENT_EM : 0))

    const itemPages = paginate(ON_ME.map(item => wrap(`${item.what} · ${item.where}`)), rows)
    const itemsAt = Math.min(await read($, itemPage), itemPages.length - 1)
    const turnItems = (step: number) =>
      update($, itemPage, () => Math.max(0, Math.min(itemPages.length - 1, itemsAt + step)))

    // The goals column as lines: a header per goal, and the open goal's fixed lines under it.
    // A page that starts inside the open goal repeats its header, so a fixed line never stands alone.
    type Row = { goal: number; fixed?: number }
    const rowHeight = (row: Row) => {
      const goal = GOALS[row.goal]
      if (row.fixed === undefined) {
        return wrap(row.goal === goalAt ? goal.goal : `${goal.goal} · ${goal.fixed.length}`)
      }
      const fixed = goal.fixed[row.fixed]
      return wrap(`${fixed.text} · ${fixed.source}`, 4)
    }
    const pagesFor = (opened: number) => {
      const all: Row[] = GOALS.flatMap((goal, i) =>
        i === opened ? [{ goal: i }, ...goal.fixed.map((_, j) => ({ goal: i, fixed: j }))] : [{ goal: i }],
      )
      if (all.reduce((sum, row) => sum + rowHeight(row), 0) <= rows) {
        return [all]
      }
      const pages: Row[][] = [[]]
      let used = 0
      for (const row of all) {
        if (used + rowHeight(row) > rows - 1 && pages[pages.length - 1].length > 0) {
          pages.push([])
          used = 0
          if (row.fixed !== undefined) {
            pages[pages.length - 1].push({ goal: row.goal })
            used += rowHeight({ goal: row.goal })
          }
        }
        pages[pages.length - 1].push(row)
        used += rowHeight(row)
      }
      return pages
    }
    const goalPages = pagesFor(goalAt)
    const goalsAt = Math.min(await read($, goalPage), goalPages.length - 1)
    const turnGoals = (step: number) =>
      update($, goalPage, () => Math.max(0, Math.min(goalPages.length - 1, goalsAt + step)))
    // Opening a goal turns to the page where it starts.
    const pick = async (i: number) => {
      await update($, openGoal, () => i)
      await update($, goalPage, () => Math.max(0, pagesFor(i).findIndex(page => page.some(row => row.goal === i))))
    }
    const kindIcon = (kind: Kind | undefined) => icon(kind ?? 'constraint', kind ?? 'constraint')

    // Each column has its own fixed half and keeps its arrows on the bottom line, beside the toggle.
    const column = (body: JSX.Element[], nav: JSX.Element | false) => (
      <Box width="50%" minWidth={0} flexShrink={0} flexDirection="column">
        {/* With arrows, the list gets all lines but the last and is cut there, so the arrows always show. */}
        <Box flexDirection="column" height={nav ? rows - 1 : rows} overflow="hidden">{body}</Box>
        {nav}
      </Box>
    )

    return (
      <Box position="relative" height={rows} columnGap={4} paddingRight={6}>
        {column(
          GOALS.length === 0
            ? [line(icon('goalIdle', 'goal'), <Text dimColor>?</Text>)]
            : goalPages[goalsAt]
                .reduce<Row[][]>((groups, row) => {
                  const last = groups[groups.length - 1]
                  if (last && last[0].goal === row.goal) last.push(row)
                  else groups.push([row])
                  return groups
                }, [])
                .map(group => {
                  const i = group[0].goal
                  const goal = GOALS[i]
                  const isOpenGoal = i === goalAt
                  // Each goal is one whole clickable card, open or not, so every goal starts at the same edge.
                  return (
                    <Button key={`g${i}`} plain label={goal.goal} onPress={() => pick(i)}>
                      <Box flexDirection="column">
                        {group.map(row =>
                          row.fixed === undefined
                            ? line(
                                icon(isOpenGoal ? 'goal' : 'goalIdle', 'goal'),
                                isOpenGoal ? <Text bold>{goal.goal}</Text> : <Text>{goal.goal} <Text dimColor>· {goal.fixed.length}</Text></Text>,
                              )
                            : (
                                <Box paddingLeft={3}>
                                  {line(
                                    kindIcon(goal.fixed[row.fixed].kind),
                                    <Text>{goal.fixed[row.fixed].text} <Text dimColor>· {goal.fixed[row.fixed].source}</Text></Text>,
                                  )}
                                </Box>
                              ),
                        )}
                      </Box>
                    </Button>
                  )
                }),
          arrows('goals', goalsAt, goalPages.length, turnGoals),
        )}
        {column(
          itemPages[itemsAt].map(i =>
            line(markIcon(ON_ME[i]), <Text>{ON_ME[i].what} <Text dimColor>· {ON_ME[i].where}</Text></Text>),
          ),
          arrows('items', itemsAt, itemPages.length, turnItems),
        )}
        {corner}
      </Box>
    )
  })
}
