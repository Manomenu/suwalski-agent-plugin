// Small line icons in Catppuccin colours: Mocha by default, Latte when the surface is light.
const svg = (cls: string, body: string) =>
  `<svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">` +
  `<style>.c{color:${cls}}@media (prefers-color-scheme: light){.c{color:LATTE}}</style><g class="c" stroke="currentColor">${body}</g></svg>`

const pair = (mocha: string, latte: string, body: string) => svg(mocha, body).replace('LATTE', latte)
const target = `<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1.6" fill="currentColor"/>`
const dot = `<circle cx="12" cy="12" r="6" fill="currentColor" stroke="none"/><circle cx="12" cy="12" r="9.5" stroke-opacity="0.35"/>`

export const ICONS = {
  goal: pair('#cba6f7', '#8839ef', target),
  goalIdle: pair('#9399b2', '#7c7f93', target),
  // The four kinds of what is fixed under a goal.
  fact: pair('#89dceb', '#04a5e5', `<rect x="3" y="8" width="18" height="8" rx="1.5"/><path d="M7 8v3M11 8v4M15 8v3M19 8v2"/>`),
  constraint: pair('#fab387', '#fe640b', `<rect x="5" y="11" width="14" height="10" rx="2.5"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/>`),
  // A gavel: a ruling made. A clipboard with a tick: what the result must pass. Shapes after Lucide (ISC).
  decision: pair('#b4befe', '#7287fd', `<path d="m14.5 12.5-8 8a2.1 2.1 0 1 1-3-3l8-8"/><path d="m16 16 6-6"/><path d="m8 8 6-6"/><path d="m9 7 8 8"/><path d="m21 11-8-8"/>`),
  requirement: pair('#94e2d5', '#179299', `<rect x="8" y="2" width="8" height="4" rx="1"/><path d="M16 4h2a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h2"/><path d="m9 14 2 2 4-4"/>`),
  blocked: pair('#f38ba8', '#d20f39', dot),
  yours: pair('#f9e2af', '#df8e1d', dot),
}
export type IconName = keyof typeof ICONS
