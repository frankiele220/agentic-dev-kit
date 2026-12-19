import { atom, read, update } from 'claude-code'
import type { Hook, Register, RenderChildren } from 'claude-code'

type Engine = Parameters<Hook<'session.start'>>[0]

import type { LogItem, Running, Step } from '../types'
import { iconFor, iconForRole } from './agent-icons'
import type { AgentIcon } from './agent-icons'

// Change the tag when a step's fields change: it declines what an earlier version stored.
const steps = atom({ plugin: 'progress-band', key: 'steps' } as const, [] as Step[], { shape: 'steps-2' })
const openSteps = atom({ plugin: 'progress-band', key: 'openSteps' } as const, [] as number[])
const lastDone = atom({ plugin: 'progress-band', key: 'lastDone' } as const, null as string | null)
const shells = atom({ plugin: 'progress-band', key: 'shells' } as const, [] as Running[])
const current = atom({ plugin: 'progress-band', key: 'current' } as const, null as Running | null)
const isHidden = atom({ plugin: 'progress-band', key: 'isHidden' } as const, false)
const isFolded = atom({ plugin: 'progress-band', key: 'isFolded' } as const, false)
const tick = atom({ plugin: 'progress-band', key: 'tick' } as const, 0)
const agentStart = atom({ plugin: 'progress-band', key: 'agentStart' } as const, {} as Record<string, number>)

const PLAN_TOOL = 'mcp__ccd_turn__update_plan'
const cut = (s: string, n: number) => (s.length > n ? s.slice(0, n - 1) + '…' : s)
const ago = (ms: number) => {
  const s = Math.max(0, Math.round(ms / 1000))
  if (s < 60) return `${s}s`
  const m = Math.floor(s / 60)
  return m < 60 ? `${m}m${String(s % 60).padStart(2, '0')}s` : `${Math.floor(m / 60)}h${m % 60}m`
}

type PlanArgs = {
  items?: { content: string; status: Step['status'] }[]
  advance?: boolean
  done?: number[]
  start?: number
}

// Apply one update_plan call to the step list the way the app does.
const applyPlan = (list: Step[], a: PlanArgs, now: number): { list: Step[]; finished: string[] } => {
  const stamp = (next: Step[]) =>
    next.map(st => ({
      ...st,
      startedAt: st.status !== 'pending' ? (st.startedAt ?? now) : st.startedAt,
      endedAt: st.status === 'completed' ? (st.endedAt ?? now) : undefined,
    }))
  if (Array.isArray(a.items)) {
    // A new list keeps the log and times of a step with the same words.
    const next = a.items.map(i => {
      const old = list.find(o => o.content === String(i.content))
      return { content: String(i.content), status: i.status, startedAt: old?.startedAt, endedAt: old?.endedAt, log: old?.log ?? [] }
    })
    const finished = next
      .filter(st => st.status === 'completed' && list.find(o => o.content === st.content)?.status !== 'completed')
      .map(st => st.content)
    return { list: stamp(next), finished }
  }
  const next = list.map(s => ({ ...s }))
  const finished: string[] = []
  const complete = (i: number) => {
    if (next[i] && next[i].status !== 'completed') {
      next[i].status = 'completed'
      finished.push(next[i].content)
    }
  }
  if (a.advance) {
    const cur = next.findIndex(s => s.status === 'in_progress')
    if (cur >= 0) complete(cur)
    const pend = next.findIndex(s => s.status === 'pending')
    const p = next[pend]
    if (p) p.status = 'in_progress'
  }
  for (const n of a.done ?? []) complete(n - 1)
  const st = typeof a.start === 'number' ? next[a.start - 1] : undefined
  if (st) {
    next.forEach(s => {
      if (s.status === 'in_progress') s.status = 'pending'
    })
    st.status = 'in_progress'
  }
  return { list: stamp(next), finished }
}

// A step written as `<task>: <role> (<where>, <model>)` splits into its parts,
// so the band can show `role · task` and the model as a tag.
type StepParts = { role?: string; task: string; model?: string }
const parseStep = (content: string): StepParts => {
  const m = content.match(/^(.*\S)\s*:\s*([^:()]{1,40}?)\s*(?:\(([^()]*)\))?\s*$/)
  if (!m || !m[1] || !m[2]) return { task: content }
  const model = m[3]?.match(/\b(opus|sonnet|haiku|fable)\b/i)?.[1]
  return {
    role: m[2],
    task: m[1],
    ...(model ? { model: model[0]?.toUpperCase() + model.slice(1).toLowerCase() } : {}),
  }
}

const describe = (e: { tool: string } & Record<string, unknown>): string => {
  const d = typeof e.description === 'string' ? e.description : ''
  if (e.tool === 'Bash') return `Bash — ${cut(d || String(e.command ?? ''), 50)}`
  if (e.tool === 'Agent') return `giao việc — ${cut(d, 50)}`
  const short = e.tool.startsWith('mcp__') ? (e.tool.split('__').pop() ?? e.tool) : e.tool
  return d ? `${short} — ${cut(d, 50)}` : short
}

type Block = { type?: string; name?: string; input?: Record<string, unknown> }

// Rebuild the steps and their logs from the conversation, for when this copy of
// the mod did not see the update_plan calls (installed mid-session, reloaded with
// a new state shape, or a resumed session). Times are unknown, so none are set.
const replay = (msgs: { role: string; content: unknown }[]): Step[] => {
  let list: Step[] = []
  for (const m of msgs) {
    if (m.role !== 'assistant' || !Array.isArray(m.content)) continue
    for (const b of m.content as Block[]) {
      if (b.type !== 'tool_use' || !b.name || !b.input) continue
      if (b.name === PLAN_TOOL) {
        list = applyPlan(list, b.input as PlanArgs, 0).list
        continue
      }
      const i = list.findIndex(st => st.status === 'in_progress')
      const st = list[i]
      if (!st) continue
      const sub = b.name === 'Agent' && typeof b.input.subagent_type === 'string' ? b.input.subagent_type : undefined
      const item: LogItem = { label: describe({ ...b.input, tool: b.name }), at: 0, ...(sub ? { agent: sub } : {}) }
      list = list.map((x, j) => (j === i ? { ...x, log: [...x.log, item].slice(-40) } : x))
    }
  }
  return list.map(st => ({ ...st, startedAt: undefined, endedAt: undefined }))
}

let isRecovering = false
async function recover($: Engine): Promise<void> {
  if (isRecovering || (await read($, steps)).length > 0) return
  isRecovering = true
  try {
    const msgs = await $.session.messages({ as: 'api' })
    const list = replay(msgs as { role: string; content: unknown }[])
    if (list.length > 0 && (await read($, steps)).length === 0) await update($, steps, () => list)
  } finally {
    isRecovering = false
  }
}

export const register: Register = (on, options) => {
  const human = typeof options.humanName === 'string' && options.humanName.trim() ? options.humanName.trim() : undefined

  on('session.start', async ($, e, next) => {
    await $.command.register({
      name: 'progress-band',
      description: 'Bật/tắt dải tiến độ phía trên ô nhập',
    })
    $.clock.every(2000, async () => {
      const agents = await $.agent.list()
      const busy =
        agents.some(a => a.status === 'running' || a.status === 'pending') ||
        (await read($, shells)).length > 0 ||
        (await read($, current)) !== null
      if (busy) await update($, tick, n => n + 1)
    })
    const ran = await next(e)
    void recover($).catch(() => undefined)
    return ran
  })

  // Stamp each subagent's start, so its elapsed time counts from the spawn.
  on('agent.spawn', async ($, e, next) => {
    const ran = await next(e)
    if (ran.agentId) {
      const now = await $.clock.now()
      const id = ran.agentId
      await update($, agentStart, m => ({ ...m, [id]: now }))
    }
    return ran
  }).catch(($, e, next) => next(e))

  on('command.run', { command: 'progress-band' }, async $ => {
    const hidden = await update($, isHidden, h => !h)
    return { text: hidden ? 'Đã ẩn dải tiến độ. Gõ /progress-band để hiện lại.' : 'Đã hiện dải tiến độ.' }
  })

  on('tool.call', async ($, e, next) => {
    const isMain = e.agentId === undefined
    const raw = e as unknown as { tool: string } & Record<string, unknown>

    if (isMain && e.tool === PLAN_TOOL) {
      const ran = await next(e)
      const old = await read($, steps)
      const { list, finished } = applyPlan(old, raw as PlanArgs, await $.clock.now())
      await update($, steps, () => list)
      if (Array.isArray((raw as PlanArgs).items)) await update($, openSteps, () => [])
      if (finished.length > 0) await update($, lastDone, () => finished[finished.length - 1])
      return ran
    }

    if (!isMain) return next(e)

    const now = await $.clock.now()
    const me: Running = { id: e.tool_use_id, label: describe(raw), startedAt: now }
    await update($, current, () => me)
    try {
      const ran = await next(e)
      const sub = e.tool === 'Agent' && typeof raw.subagent_type === 'string' ? raw.subagent_type : undefined
      const item: LogItem = { label: me.label, at: now, isError: ran.deny !== undefined || ran.isError === true, ...(sub ? { agent: sub } : {}) }
      await update($, steps, l => {
        const i = l.findIndex(st => st.status === 'in_progress')
        const st = l[i]
        return st ? l.map((x, j) => (j === i ? { ...x, log: [...x.log, item].slice(-40) } : x)) : l
      })
      if (e.tool === 'Bash' && raw.run_in_background === true && ran.deny === undefined) {
        const r = (ran as { result?: { backgroundTaskId?: string } }).result
        const id = r?.backgroundTaskId ?? e.tool_use_id
        const label = cut(String(raw.description || raw.command || 'lệnh nền'), 60)
        await update($, shells, l => [...l.filter(s => s.id !== id), { id, label, startedAt: now }])
      }
      return ran
    } finally {
      await update($, current, c => (c?.id === me.id ? null : c))
    }
  }).catch(($, e, next) => next(e))

  // At each main turn end, drop background shells the engine no longer lists.
  on('classic.Stop', async ($, e, next) => {
    const live = new Set((e.background_tasks ?? []).map(t => t.id))
    await update($, shells, l => l.filter(s => live.has(s.id)))
    return next(e)
  }).catch(($, e, next) => next(e))

  on('ui.render', { component: 'AbovePrompt' }, async ($, e, next) => {
    if (e.props.hasSurvey || (await read($, isHidden))) return next(e)
    await read($, tick)
    const ui = $.ui.resolve(e)
    const { Box, Button, Text } = ui
    const Svg = e.surface !== 'terminal' && 'Svg' in ui ? ui.Svg : undefined
    const width = Math.max(30, (e.props.bodyColumns ?? 80) - 6)
    const now = await $.clock.now()

    const list = await read($, steps)
    const cur = await read($, current)
    const bg = await read($, shells)
    const agents = (await $.agent.list()).filter(
      a => a.status === 'running' || a.status === 'pending' || a.status === 'waiting',
    )
    const starts = await read($, agentStart)

    type Row = { key: string; icon: Icon; text: string; time?: string; count?: string; step?: number; log?: LogItem[]; agent?: AgentIcon; role?: AgentIcon; parts?: StepParts }
    const rows: Row[] = list.map((st, i) => {
      const spent = st.startedAt ? ago((st.endedAt ?? now) - st.startedAt) : undefined
      const n = st.log.length
      return {
        key: `s${i}`,
        icon: st.status === 'completed' ? 'done' : st.status === 'in_progress' ? 'spin' : 'todo',
        text: st.content,
        time: spent,
        count: n > 0 ? `${n} việc` : undefined,
        step: i,
        log: st.log,
        role: iconForRole(parseStep(st.content).role, human),
        parts: parseStep(st.content),
      }
    })
    for (const a of agents) {
      const who = a.type && a.type !== 'teammate' ? a.type : a.name ?? 'subagent'
      rows.push({ key: `a${a.id}`, icon: 'agent', agent: iconFor(a.type), text: `${who}: ${a.description}`, time: ago(now - (starts[a.id] ?? now)) })
    }
    for (const b of bg) {
      rows.push({ key: `b${b.id}`, icon: 'bg', text: `Chạy nền: ${b.label}`, time: ago(now - b.startedAt) })
    }
    if (rows.length === 0 && !(cur && e.props.isWorking)) return next(e)

    const nDone = list.filter(st => st.status === 'completed').length
    const active = list.findIndex(st => st.status === 'in_progress')
    const parts: string[] = []
    if (list.length > 0) {
      parts.push(
        nDone === list.length
          ? `Xong cả ${list.length} bước`
          : active >= 0
            ? `Bước ${active + 1}/${list.length}`
            : `${nDone}/${list.length} bước đã xong`,
      )
    }
    if (cur && e.props.isWorking) parts.push(`đang làm: ${cur.label} · ${ago(now - cur.startedAt)}`)
    else if (agents.length + bg.length > 0) parts.push(`${agents.length + bg.length} việc đang chạy`)
    const header = cut(parts.join(' · ') || 'Tiến độ', width - 16)

    const folded = await read($, isFolded)
    const open = new Set(await read($, openSteps))
    const shown = folded
      ? rows.filter(r => r.icon === 'spin').slice(0, 1)
      : rows

    const glyph = (icon: Icon, agent?: AgentIcon) =>
      agent ? (
        Svg ? (
          <Svg source={agent.svg} alt={ALT.agent} width={18} height={18} />
        ) : (
          <Text color={agent.color}>{agent.glyph}</Text>
        )
      ) : Svg ? (
        <Svg source={ICON[icon]} alt={ALT[icon]} width={18} height={18} isInteractive={icon === 'spin' || icon === 'agent' || icon === 'bg'} />
      ) : (
        <Text color={icon === 'agent' ? 'suggestion' : icon === 'bg' ? 'warning' : undefined} dimColor={icon === 'todo'}>
          {TEXT_ICON[icon]}
        </Text>
      )

    const roleIcon = (icon: AgentIcon) =>
      Svg ? <Svg source={icon.svg} alt={ALT.agent} width={16} height={16} /> : <Text color={icon.color}>{icon.glyph}</Text>

    const blankIcon = () =>
      Svg ? <Svg source={BLANK} alt="" width={16} height={16} /> : <Text>{' '}</Text>

    // Right-hand columns have fixed widths so they line up across rows. A column
    // is only rendered when at least one visible row uses it.
    const hasModel = shown.some(r => r.parts?.model)
    const hasCount = shown.some(r => r.count)
    const hasButton = !folded && shown.some(r => r.step !== undefined && (r.log?.length ?? 0) > 0)
    const col = (w: number, child: RenderChildren) => (
      <Box width={w} flexShrink={0} flexDirection="row" justifyContent="flex-end">
        {child}
      </Box>
    )

    const MAX_LOG = 8
    const body: RenderChildren[] = []
    for (const r of shown) {
      const hasLog = !folded && r.step !== undefined && (r.log?.length ?? 0) > 0
      const isOpen = hasLog && open.has(r.step as number)
      body.push(
        <Box flexDirection="row" alignItems="center" gap="sm">
          {glyph(r.icon, r.agent)}
          {r.step !== undefined ? (r.role ? roleIcon(r.role) : blankIcon()) : null}
          <Box flexDirection="row" flexGrow={1} flexShrink={1} minWidth={0}>
            {r.parts?.role ? (
              <Text wrap="wrap" maxLines={2} dimColor={r.icon === 'todo'}>
                <Text weight="medium">{r.parts.role}</Text>
                {` · ${r.parts.task}`}
              </Text>
            ) : (
              <Text wrap="wrap" maxLines={2} dimColor={r.icon === 'todo'}>{r.text}</Text>
            )}
          </Box>
          {hasModel
            ? col(7, <Text size="footnote" dimColor tabular wrap="truncate-end">{r.parts?.model ?? ''}</Text>)
            : null}
          {col(7, <Text dimColor tabular wrap="truncate-end">{r.time ?? ''}</Text>)}
          {hasCount
            ? col(8, <Text dimColor tabular wrap="truncate-end">{r.count ?? ''}</Text>)
            : null}
          {hasButton ? (
            <Box width={11} flexShrink={0} flexDirection="row" justifyContent="flex-end">
              {hasLog ? (
                <Button
                  key={`d${r.step}`}
                  label={isOpen ? '▾ Ẩn' : '▸ Chi tiết'}
                  onPress={() =>
                    update($, openSteps, l => (l.includes(r.step as number) ? l.filter(x => x !== r.step) : [...l, r.step as number]))
                  }
                />
              ) : null}
            </Box>
          ) : null}
        </Box>,
      )
      if (isOpen && r.log) {
        const log = r.log
        const hidden = log.length - MAX_LOG
        if (hidden > 0) body.push(<Box paddingLeft={4}><Text dimColor>{`… ${hidden} việc trước`}</Text></Box>)
        for (const it of log.slice(-MAX_LOG)) {
          body.push(
            <Box paddingLeft={4} flexDirection="row" alignItems="center" gap="sm">
              {it.agent && iconFor(it.agent) ? roleIcon(iconFor(it.agent) as AgentIcon) : <Text dimColor>{it.isError ? ' ' : '·'}</Text>}
              <Text wrap="wrap" dimColor={!it.isError} color={it.isError ? 'error' : undefined}>
                {`${it.isError ? '✗ ' : ''}${it.label}${it.agent ? ` (${it.agent})` : ''}`}
              </Text>
            </Box>,
          )
        }
      }
    }

    return (
      <Box flexDirection="column" borderStyle="round" borderColor="subtle" paddingX="md" paddingY="sm" gap="xs">
        <Box flexDirection="row" justifyContent="space-between" alignItems="center">
          <Text>{header}</Text>
          <Button key="fold" label={folded ? `▸ Mở rộng (${rows.length})` : '▾ Thu gọn'} onPress={() => update($, isFolded, f => !f)} />
        </Box>
        {body}
      </Box>
    )
  })
}

const BLANK = '<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 16 16"/>'

type Icon = 'done' | 'spin' | 'todo' | 'agent' | 'bg'
const TEXT_ICON: Record<Icon, string> = { done: '✔', spin: '◐', todo: '◌', agent: '◑', bg: '◔' }
const ALT: Record<Icon, string> = { done: 'Đã xong', spin: 'Đang làm', todo: 'Chưa làm', agent: 'Subagent đang chạy', bg: 'Chạy nền' }
// Icons drawn like the app's own task list: filled check, spinning arc, dashed ring.
const THEME = '<style>.f{fill:#5c5d6b}.s{stroke:#5c5d6b}.t{stroke:#c9c9d1}.a{stroke:#378add}.w{stroke:#ba7517}.k{stroke:#fff}@media (prefers-color-scheme:dark){.f{fill:#c9c9d1}.s{stroke:#c9c9d1}.t{stroke:#55565f}.k{stroke:#1f1f1f}}</style>'
const spinner = (cls: string) =>
  `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 18 18" width="18" height="18">${THEME}<circle cx="9" cy="9" r="6.5" fill="none" class="t" stroke-width="1.6"/><path d="M9 2.5a6.5 6.5 0 0 1 6.5 6.5" fill="none" class="${cls}" stroke-width="1.6" stroke-linecap="round"><animateTransform attributeName="transform" type="rotate" from="0 9 9" to="360 9 9" dur="0.9s" repeatCount="indefinite"/></path></svg>`
const ICON: Record<Icon, string> = {
  done: `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 18 18" width="18" height="18">${THEME}<circle cx="9" cy="9" r="7.5" class="f"/><path d="M5.6 9.2l2.3 2.3 4.5-4.7" fill="none" class="k" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/></svg>`,
  spin: spinner('s'),
  todo: `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 18 18" width="18" height="18">${THEME}<circle cx="9" cy="9" r="6.5" fill="none" class="s" stroke-width="1.4" stroke-dasharray="2.6 2.4"/></svg>`,
  agent: spinner('a'),
  bg: spinner('w'),
}
