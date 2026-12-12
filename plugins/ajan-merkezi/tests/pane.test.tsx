import { expect, test } from 'claude-code/testing'

const PANE = {
  plugin: 'ajan-merkezi',
  component: 'Pane',
  requestId: 'ajan-merkezi',
  props: {
    title: 'Ajan Merkezi',
    isFocused: false,
    bodyColumns: 50,
    placement: 'dock',
    scroll: { offset: 0, bodyRows: 40 },
    view: {},
  },
} as const

test('panel kategorileri çizer, YouTube açık gelir', async $ => {
  for (const surface of ['terminal', 'desktop', 'vscode', 'mobile'] as const) {
    const ui = await $.ui.mount({ ...PANE, surface })
    expect(await ui.find({ type: 'Button', key: 'kat-youtube' })).toBeDefined()
    expect(await ui.find({ type: 'Button', key: 'kat-sosyal' })).toBeDefined()
    expect(await ui.find({ type: 'Button', key: 'kat-uygulama' })).toBeDefined()
    expect(await ui.find({ type: 'Button', key: 'kat-api' })).toBeDefined()
    expect(await ui.find({ type: 'Button', key: 'arac-moneyprinterturbo' })).toBeDefined()
    expect(await ui.find({ type: 'Button', key: 'arac-postiz' })).toBeUndefined()
    await ui.unmount()
  }
})

test('araca basınca kurulum istemi gider; mod seçimi isteme yansır', async ($, on) => {
  const giden: string[] = []
  on('prompt.submit', (_, e) => {
    giden.push(e.text)
    return { text: e.text }
  })
  const ui = await $.ui.mount({ ...PANE, surface: 'desktop' })
  await ui.press({ key: 'arac-moneyprinterturbo' })
  expect(giden[0]).toContain('python3 betikler/kur.py kur moneyprinterturbo')
  expect(giden[0]).toContain('onay iste')

  await ui.press({ key: 'mod-otomatik' })
  await ui.press({ key: 'arac-tam-hat' })
  expect(giden[1]).toContain('--mod otomatik')

  await ui.press({ key: 'kat-sosyal' })
  expect(await ui.find({ type: 'Button', key: 'arac-postiz' })).toBeDefined()
  expect(await ui.find({ type: 'Button', key: 'arac-moneyprinterturbo' })).toBeUndefined()
  await ui.unmount()
})
