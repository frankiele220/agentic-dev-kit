import { expect, test } from 'claude-code/testing'

const BAND = {
  plugin: 'progress-band',
  component: 'AbovePrompt',
  requestId: 'band',
  props: {
    hasSurvey: false,
    isCollapsed: false,
    isWorking: true,
    maxRows: 10,
    bodyColumns: 100,
    scroll: { offset: 0, bodyRows: 10 },
    view: {},
  },
} as const

test('band shows the current step, the last finished step and a background shell', async ($, on) => {
  on('command.register', () => ({ value: { command: 'progress-band' } }))
  on('agent.list', () => ({ value: [] }))
  on('clock.every', () => ({ value: undefined }))
  on('clock.now', () => ({ value: 1000 }))
  on('session.start', (_, e) => ({ cwd: e.cwd }))
  on('tool.call', (_, e) =>
    e.tool === 'Bash' ? { result: { stdout: '', stderr: '', interrupted: false, backgroundTaskId: 'b1' } } : { result: {} },
  )

  await $.session.start({ cwd: '/', surface: 'desktop', isInteractive: true })
  await $.tool.call({
    tool: 'mcp__ccd_turn__update_plan',
    items: [
      { content: 'Read skill', status: 'in_progress' },
      { content: 'Build mod', status: 'pending' },
      { content: 'Install', status: 'pending' },
    ],
  } as never)
  await $.tool.call({ tool: 'mcp__ccd_turn__update_plan', advance: true } as never)
  await $.tool.call({ tool: 'Bash', command: 'deploy.sh', description: 'CI deploy', run_in_background: true })
  await $.tool.call({ tool: 'Bash', command: 'npm test', description: 'Run unit tests' })

  const ui = await $.ui.mount({ ...BAND, surface: 'desktop' })
  expect((await ui.find({ type: 'Text', text: /^Bước/ }))?.text).toMatch(/^Bước 2\/3/)
  expect((await ui.find({ type: 'Text', text: /Read skill/ }))?.text).toBe('Read skill')
  expect((await ui.find({ type: 'Text', text: /Install/ }))?.text).toBe('Install')
  expect((await ui.find({ type: 'Text', text: /Chạy nền/ }))?.text).toMatch(/CI deploy/)
  // Fold from the band itself: only the current step stays; then open again.
  await ui.press({ key: 'fold' })
  expect(await ui.find({ type: 'Text', text: /Read skill/ })).toBeUndefined()
  expect((await ui.find({ type: 'Text', text: /Build mod/ }))?.text).toBe('Build mod')
  await ui.press({ key: 'fold' })
  expect((await ui.find({ type: 'Text', text: /Read skill/ }))?.text).toBe('Read skill')
  expect(await ui.find({ type: 'Svg' })).toBeDefined()
  // Step details: closed by default, ▸ opens them, ▾ closes them again.
  expect(await ui.find({ type: 'Text', text: /Run unit tests/ })).toBeUndefined()
  await ui.press({ key: 'd1' })
  expect((await ui.find({ type: 'Text', text: /Run unit tests/ }))?.text).toMatch(/Bash — Run unit tests/)
  await ui.press({ key: 'd1' })
  expect(await ui.find({ type: 'Text', text: /Run unit tests/ })).toBeUndefined()
  const term = await $.ui.mount({ ...BAND, surface: 'terminal' })
  expect((await term.find({ type: 'Text', text: /✔/ }))?.text).toBe('✔')
  await term.unmount()
  await ui.unmount()
})

test('each agent type gets its Duotone icon; an unknown type keeps the spinner', async ($, on) => {
  const types = [
    'product-manager', 'business-analyst', 'solution-architect', 'system-architect', 'ui-designer',
    'api-engineer', 'backend-engineer', 'data-engineer', 'frontend-engineer', 'mobile-engineer', 'test-engineer',
    'code-reviewer', 'qc-engineer', 'devops-engineer', 'release-manager',
  ]
  const agents = [...types, 'plugin:backend-engineer', 'Explore'].map((type, i) => ({
    id: `a${i}`, description: `job ${type}`, type, status: 'running', kind: 'local_agent',
  }))
  on('agent.list', () => ({ value: agents as never }))
  on('clock.now', () => ({ value: 1000 }))

  const ui = await $.ui.mount({ ...BAND, props: { ...BAND.props, maxRows: 40 }, surface: 'desktop' })
  const all = await ui.findAll({ type: 'Svg' })
  expect(all.length).toBe(17)
  expect(String(all[6]?.props.source)).toContain('#2d63c1')
  expect(String(all[6]?.props.source)).toContain('#85baff')
  expect(String(all[7]?.props.source)).toContain('#00778b')
  expect(String(all[7]?.props.source)).toContain('#54d8eb')
  expect(String(all[15]?.props.source)).toContain('#2d63c1')
  expect(String(all[16]?.props.source)).toContain('animateTransform')
  await ui.unmount()

  const term = await $.ui.mount({ ...BAND, props: { ...BAND.props, maxRows: 40 }, surface: 'terminal' })
  expect((await term.find({ type: 'Text', text: /^▤$/ }))?.props.color).toBe('#2d63c1')
  expect((await term.find({ type: 'Text', text: /^⇉$/ }))?.props.color).toBe('#00778b')
  expect((await term.find({ type: 'Text', text: /^◑$/ }))?.text).toBe('◑')
  await term.unmount()
})

test('a step naming an agent and its giao-việc line show that agent icon', async ($, on) => {
  on('command.register', () => ({ value: { command: 'progress-band' } }))
  on('agent.list', () => ({ value: [] }))
  on('clock.every', () => ({ value: undefined }))
  on('clock.now', () => ({ value: 1000 }))
  on('session.start', (_, e) => ({ cwd: e.cwd }))
  on('tool.call', () => ({ result: {} }))

  await $.session.start({ cwd: '/', surface: 'desktop', isInteractive: true })
  await $.tool.call({
    tool: 'mcp__ccd_turn__update_plan',
    items: [{ content: 'Write the API: backend-engineer (Opus)', status: 'in_progress' }],
  } as never)
  await $.tool.call({ tool: 'Agent', description: 'Build report API', subagent_type: 'backend-engineer', prompt: 'x' } as never)

  const ui = await $.ui.mount({ ...BAND, surface: 'desktop' })
  // status spinner + role icon on the step row
  expect((await ui.findAll({ type: 'Svg' })).length).toBe(2)
  await ui.press({ key: 'd0' })
  const svgs = await ui.findAll({ type: 'Svg' })
  expect(svgs.length).toBe(3)
  expect(String(svgs[2]?.props.source)).toContain('#2d63c1')
  expect((await ui.find({ type: 'Text', text: /Build report API/ }))?.text).toMatch(/\(backend-engineer\)$/)
  await ui.unmount()
})

test('a plan step written for data-engineer shows its icon', async ($, on) => {
  on('command.register', () => ({ value: { command: 'progress-band' } }))
  on('agent.list', () => ({ value: [] }))
  on('clock.every', () => ({ value: undefined }))
  on('clock.now', () => ({ value: 1000 }))
  on('session.start', (_, e) => ({ cwd: e.cwd }))
  on('tool.call', () => ({ result: {} }))

  await $.session.start({ cwd: '/', surface: 'desktop', isInteractive: true })
  await $.tool.call({
    tool: 'mcp__ccd_turn__update_plan',
    items: [{ content: 'Pull the data: data-engineer (Opus)', status: 'in_progress' }],
  } as never)

  const ui = await $.ui.mount({ ...BAND, surface: 'desktop' })
  // status spinner + role icon on the step row
  const svgs = await ui.findAll({ type: 'Svg' })
  expect(svgs.length).toBe(2)
  expect(String(svgs[1]?.props.source)).toContain('#00778b')
  await ui.unmount()
})

test('steps the mod did not see are rebuilt from the conversation', async ($, on) => {
  on('command.register', () => ({ value: { command: 'progress-band' } }))
  on('agent.list', () => ({ value: [] }))
  on('clock.every', () => ({ value: undefined }))
  on('clock.now', () => ({ value: 1000 }))
  on('session.start', (_, e) => ({ cwd: e.cwd }))
  on('session.messages', () => ({
    value: [
      { role: 'user', content: 'go' },
      {
        role: 'assistant',
        content: [
          { type: 'tool_use', id: 't1', name: 'mcp__ccd_turn__update_plan', input: { items: [
            { content: 'Plan: orchestrator', status: 'in_progress' },
            { content: 'Code: backend-engineer (Opus)', status: 'pending' },
          ] } },
          { type: 'tool_use', id: 't2', name: 'mcp__ccd_turn__update_plan', input: { advance: true } },
          { type: 'tool_use', id: 't3', name: 'Agent', input: { description: 'Build API', subagent_type: 'backend-engineer' } },
        ],
      },
    ] as never,
  }))

  await $.session.start({ cwd: '/', surface: 'desktop', isInteractive: true })
  // The rebuild runs after session.start answers: draw again until it has landed.
  let ui = await $.ui.mount({ ...BAND, surface: 'desktop' })
  let head = await ui.find({ type: 'Text', text: /^Bước/ })
  for (let i = 0; i < 50 && !head; i++) {
    await ui.unmount()
    ui = await $.ui.mount({ ...BAND, surface: 'desktop' })
    head = await ui.find({ type: 'Text', text: /^Bước/ })
  }
  expect(head?.text).toMatch(/^Bước 2\/2/)
  expect((await ui.find({ type: 'Text', text: /· Plan$/ }))?.text).toBe('orchestrator · Plan')
  await ui.press({ key: 'd1' })
  expect((await ui.find({ type: 'Text', text: /Build API/ }))?.text).toMatch(/backend-engineer/)
  await ui.unmount()
})

test('a step shows as role · task with the model as a tag, never cut short', async ($, on) => {
  on('command.register', () => ({ value: { command: 'progress-band' } }))
  on('agent.list', () => ({ value: [] }))
  on('clock.every', () => ({ value: undefined }))
  on('clock.now', () => ({ value: 1000 }))
  on('session.start', (_, e) => ({ cwd: e.cwd }))
  on('tool.call', () => ({ result: {} }))
  await $.session.start({ cwd: '/', surface: 'desktop', isInteractive: true })
  const long = 'Full erp.tests vs master (0 lỗi mới) + bấm thử local trên bản sao dữ liệu UP và chụp màn hình'
  await $.tool.call({
    tool: 'mcp__ccd_turn__update_plan',
    items: [
      { content: 'Ticket PM-153 + plan: orchestrator (main session, Opus)', status: 'completed' },
      { content: `${long}: qc-engineer (main session, Sonnet)`, status: 'in_progress' },
      { content: 'Duyệt merge + deploy UP: Frankie', status: 'pending' },
    ],
  } as never)
  const ui = await $.ui.mount({ ...BAND, surface: 'desktop' })
  expect((await ui.find({ type: 'Text', text: /Ticket PM-153/ }))?.text).toBe('orchestrator · Ticket PM-153 + plan')
  expect((await ui.find({ type: 'Text', text: /^Opus$/ }))?.text).toBe('Opus')
  expect((await ui.find({ type: 'Text', text: /erp.tests/ }))?.text).toBe(`qc-engineer · ${long}`)
  expect((await ui.find({ type: 'Text', text: /Duyệt merge/ }))?.text).toBe('Frankie · Duyệt merge + deploy UP')
  await ui.unmount()
})

test('orchestrator and human steps get their icons by role; titles are never read for a role', async ($, on) => {
  on('command.register', () => ({ value: { command: 'progress-band' } }))
  on('agent.list', () => ({ value: [] }))
  on('clock.every', () => ({ value: undefined }))
  on('clock.now', () => ({ value: 1000 }))
  on('session.start', (_, e) => ({ cwd: e.cwd }))
  on('tool.call', () => ({ result: {} }))
  await $.session.start({ cwd: '/', surface: 'desktop', isInteractive: true })
  await $.tool.call({
    tool: 'mcp__ccd_turn__update_plan',
    items: [
      { content: 'Ticket + plan: orchestrator (main session, Opus)', status: 'completed' },
      { content: 'Report API: backend-engineer (Opus)', status: 'completed' },
      { content: 'Duyệt release note, push, PR: Frankie', status: 'completed' },
      { content: 'Review backend-engineer diff: code review (main session, Opus)', status: 'in_progress' },
      { content: 'Duyệt merge + deploy UP: Frankie', status: 'pending' },
    ],
  } as never)

  const ui = await $.ui.mount({ ...BAND, surface: 'desktop' })
  const role = (await ui.findAll({ type: 'Svg' })).filter((_, i) => i % 2 === 1).map(x => String(x.props.source))
  expect(role.length).toBe(5)
  expect(role[0]).toContain('#6029b9') // orchestrator
  expect(role[1]).toContain('#2d63c1') // backend-engineer
  expect(role[2]).toContain('#a55b05') // Frankie, completed
  expect(role[3]).not.toContain('#2d63c1') // "code review" role: no icon, though its title names backend-engineer
  expect(role[4]).toContain('#a55b05') // Frankie, pending
  expect(role[0]).toContain('#c3a2ff') // dark drawing travels with the light one
  await ui.unmount()

  const term = await $.ui.mount({ ...BAND, surface: 'terminal' })
  expect((await term.find({ type: 'Text', text: /^⑂$/ }))?.props.color).toBe('#6029b9')
  expect((await term.findAll({ type: 'Text', text: /^👤$/ })).length).toBe(2)
  await term.unmount()
})
