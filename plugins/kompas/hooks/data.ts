import type { EngineInterface } from 'claude-code'

// What the compass shows, kept in the store shared by every session on this machine:
// the goals of a project folder under `goals:<folder>`, what waits on you in a session under `waiting:<session>`.
// fact: measured or documented; constraint: a limit from outside (a law, a contract, the platform);
// decision: the owner's choice; requirement: what the result must do, with an owner and a reason.
export type Kind = 'fact' | 'constraint' | 'decision' | 'requirement'
export type Fixed = { text: string; source: string; kind?: Kind }
export type Goal = { goal: string; fixed: Fixed[] }
export type Mark = 'blocked' | 'yours'
export type Item = { mark: Mark; what: string; where: string; since: number }
type Waiting = { where: string; items: { mark: Mark; what: string; since: number }[] }


const GOALS = 'goals:'
const WAITING = 'waiting:'

export async function readGoals($: EngineInterface, folder: string) {
  return ((await $.store.get(GOALS + folder)) as Goal[] | undefined) ?? []
}

export async function writeGoals($: EngineInterface, folder: string, goals: Goal[]) {
  await $.store.set(GOALS + folder, goals)
}

// Blocked first, then the oldest first, across all sessions.
export async function readWaiting($: EngineInterface): Promise<Item[]> {
  const keys = (await $.store.keys()).filter(key => key.startsWith(WAITING))
  const all = await Promise.all(keys.map(key => $.store.get(key) as Promise<Waiting | undefined>))
  return all
    .flatMap(entry => (entry ? entry.items.map(item => ({ ...item, where: entry.where })) : []))
    .sort((a, b) => (a.mark === b.mark ? a.since - b.since : a.mark === 'blocked' ? -1 : 1))
}

// Replaces the session's list; an item already listed keeps its age.
export async function writeWaiting($: EngineInterface, session: string, where: string, items: { mark: Mark; what: string }[]) {
  if (items.length === 0) {
    await $.store.delete(WAITING + session)
    return
  }
  const before = ((await $.store.get(WAITING + session)) as Waiting | undefined)?.items ?? []
  const now = Date.now()
  await $.store.set(WAITING + session, {
    where,
    items: items.map(item => ({ ...item, since: before.find(old => old.what === item.what)?.since ?? now })),
  })
}
