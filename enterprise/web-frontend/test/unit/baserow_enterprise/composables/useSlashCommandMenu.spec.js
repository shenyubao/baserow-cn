import { ref } from 'vue'
import { describe, expect, it, vi } from 'vitest'

import { useSlashCommandMenu } from '@baserow_enterprise/composables/useSlashCommandMenu'

describe('useSlashCommandMenu', () => {
  it('keeps the menu closed when the textarea is empty', () => {
    const text = ref('')
    const menu = useSlashCommandMenu({ textRef: text, getAvailableSkills: () => [] })
    expect(menu.open.value).toBe(false)
    expect(menu.items.value).toEqual([])
  })

  it('lists built-in and skill commands sorted by name', () => {
    const text = ref('/')
    const menu = useSlashCommandMenu({
      textRef: text,
      getAvailableSkills: () => [
        { name: 'beta', description: 'Beta skill' },
        { name: 'alpha', description: 'Alpha skill' },
      ],
    })
    expect(menu.open.value).toBe(true)
    expect(menu.items.value.map((i) => i.name)).toEqual([
      '/alpha',
      '/beta',
      '/clear',
      '/login',
      '/new',
    ])
  })

  it('does not open when the token contains whitespace', () => {
    const text = ref('/goal some task')
    const menu = useSlashCommandMenu({ textRef: text, getAvailableSkills: () => [] })
    expect(menu.open.value).toBe(false)
  })

  it('cycles highlight with ArrowDown / ArrowUp', () => {
    const text = ref('/')
    const menu = useSlashCommandMenu({ textRef: text, getAvailableSkills: () => [] })
    const length = menu.items.value.length
    menu.handleKeydown(new KeyboardEvent('keydown', { key: 'ArrowDown' }))
    expect(menu.highlight.value).toBe(1)
    menu.handleKeydown(new KeyboardEvent('keydown', { key: 'ArrowUp' }))
    expect(menu.highlight.value).toBe(0)
    menu.handleKeydown(new KeyboardEvent('keydown', { key: 'ArrowUp' }))
    expect(menu.highlight.value).toBe(length - 1)
  })

  it('ignores keys while composing', () => {
    const text = ref('/')
    const menu = useSlashCommandMenu({ textRef: text, getAvailableSkills: () => [] })
    const event = new KeyboardEvent('keydown', { key: 'Enter' })
    Object.defineProperty(event, 'isComposing', { value: true })
    const consumed = menu.handleKeydown(event)
    expect(consumed).toBe(false)
  })

  it('commits a skill on Enter and returns skill metadata', () => {
    const text = ref('/al')
    const menu = useSlashCommandMenu({
      textRef: text,
      getAvailableSkills: () => [{ name: 'alpha', description: 'Alpha skill' }],
    })
    const result = menu.commit(menu.items.value[0])
    expect(result).toMatchObject({ action: 'skill', name: 'alpha' })
    expect(text.value).toBe('')
  })

  it('commits a built-in command and returns its action', () => {
    const text = ref('/')
    const menu = useSlashCommandMenu({ textRef: text, getAvailableSkills: () => [] })
    const newItem = menu.items.value.find((i) => i.name === '/new')
    expect(newItem).toBeTruthy()
    const result = menu.commit(newItem)
    expect(result).toEqual({ action: 'new' })
  })

  it('drops skills with names that violate the allowed regex', () => {
    const text = ref('/')
    const menu = useSlashCommandMenu({
      textRef: text,
      getAvailableSkills: () => [
        { name: 'good-name', description: 'ok' },
        { name: 'bad name with spaces', description: 'no' },
      ],
    })
    const names = menu.items.value.map((i) => i.name)
    expect(names).toContain('/good-name')
    expect(names).not.toContain('/bad name with spaces')
  })

  it('does not call getAvailableSkills when the menu is closed', () => {
    const text = ref('')
    const getSkills = vi.fn(() => [])
    useSlashCommandMenu({ textRef: text, getAvailableSkills: getSkills })
    // Computed runs once for initial evaluation; we just assert it is cheap
    // by counting calls after a few keystrokes that keep it closed.
    getSkills.mockClear()
    text.value = 'no slash here'
    text.value = 'still no slash'
    expect(getSkills).not.toHaveBeenCalled()
  })
})
