// How many lines a text takes in a column of Claude Desktop, which writes in a proportional font:
// letter widths in em, and greedy wrapping at spaces, as the app wraps.
// Calibrated on screenshots at 84 and 85 columns: a goal column line holds about 22.3 em, an indented one 2 em less.
const NARROW = "ijl'.,:;|!·ıł "
const THIN = 'ftrI()-/'
const WIDTHS: [string, number][] = [
  [NARROW, 0.27], [THIN, 0.36], ['sczżźśćJ', 0.5], ['aąeękvxy', 0.53],
  ['nuoópqdbgh0123456789', 0.57], ['mw', 0.84], ['MW', 0.88],
]
const letter = (c: string) => {
  for (const [set, width] of WIDTHS) if (set.includes(c)) return width
  return c === c.toUpperCase() && c !== c.toLowerCase() ? 0.66 : 0.55
}
const width = (text: string) => [...text].reduce((sum, c) => sum + letter(c), 0)

export const EM_PER_COLUMN = 0.262
export const INDENT_EM = 2

export function lines(text: string, room: number) {
  let count = 1
  let used = 0
  for (const word of text.split(' ')) {
    const w = width(word)
    const next = used === 0 ? w : used + letter(' ') + w
    if (next <= room || used === 0) {
      used = next
    } else {
      count += 1
      used = w
    }
  }
  return count
}
