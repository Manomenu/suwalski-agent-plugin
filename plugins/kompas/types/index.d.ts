export type IsOpen = boolean
export type Index = number

declare module 'claude-code' {
  interface PluginState {
    kompas: { isOpen: IsOpen; goal: Index; page: Index; goalPage: Index; tick: Index }
  }
}
