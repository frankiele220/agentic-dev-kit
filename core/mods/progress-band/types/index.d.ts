export type LogItem = { label: string; at: number; isError?: boolean; agent?: string }
export type Step = {
  content: string
  status: 'pending' | 'in_progress' | 'completed'
  startedAt?: number
  endedAt?: number
  log: LogItem[]
}
export type Running = { id: string; label: string; startedAt: number }

declare module 'claude-code' {
  interface PluginState {
    'progress-band': {
      steps: Shaped<Step[]>
      lastDone: string | null
      shells: Running[]
      current: Running | null
      isHidden: boolean
      isFolded: boolean
      openSteps: number[]
      tick: number
      agentStart: Record<string, number>
    }
  }
}
