import { computed, ref, watch } from 'vue'

import { builtInSlashCommands } from './builtInSlashCommands'

const NAME_PATTERN = /^[A-Za-z0-9_.\-]+$/

function tokenOf(text) {
  if (typeof text !== 'string' || !text.startsWith('/')) return null
  if (text.includes(' ')) return null
  return text
}

function uniqueByName(items) {
  const seen = new Set()
  const out = []
  for (const item of items) {
    if (!item || !item.name) continue
    if (seen.has(item.name)) continue
    seen.add(item.name)
    out.push(item)
  }
  return out
}

function buildSkillItem(skill) {
  const raw = (skill && skill.name) || ''
  if (!NAME_PATTERN.test(raw)) return null
  return {
    id: `skill:${raw}`,
    name: `/${raw}`,
    description: (skill && skill.description) || '',
    icon: 'iconoir-bookmark',
    keywords: [raw, (skill && skill.description) || ''].filter(Boolean),
    action: 'skill',
    skillName: raw,
  }
}

export function useSlashCommandMenu({ textRef, getAvailableSkills }) {
  const highlight = ref(0)

  const items = computed(() => {
    const token = tokenOf(textRef.value)
    if (token === null) return []
    const lower = token.toLowerCase()
    const skills = (getAvailableSkills() || [])
      .map(buildSkillItem)
      .filter(Boolean)
    const merged = uniqueByName([...skills, ...builtInSlashCommands])
    return merged
      .filter((item) => item.name.toLowerCase().includes(lower))
      .sort((a, b) => a.name.localeCompare(b.name))
  })

  const open = computed(() => items.value.length > 0)

  watch(
    items,
    (next) => {
      if (highlight.value >= next.length) highlight.value = 0
    },
    { flush: 'sync' }
  )

  watch(
    () => tokenOf(textRef.value),
    () => {
      highlight.value = 0
    }
  )

  function clampHighlight() {
    if (items.value.length === 0) {
      highlight.value = 0
      return
    }
    if (highlight.value >= items.value.length) highlight.value = 0
    if (highlight.value < 0) highlight.value = items.value.length - 1
  }

  function handleKeydown(event) {
    if (!open.value) return false
    if (event.isComposing) return false
    clampHighlight()
    switch (event.key) {
      case 'ArrowDown':
        event.preventDefault()
        highlight.value = (highlight.value + 1) % items.value.length
        return true
      case 'ArrowUp':
        event.preventDefault()
        highlight.value =
          (highlight.value - 1 + items.value.length) % items.value.length
        return true
      case 'Tab':
      case 'Enter':
        event.preventDefault()
        return commit(items.value[highlight.value]) !== null
      case 'Escape':
        event.preventDefault()
        return true
      default:
        return false
    }
  }

  function commit(item) {
    if (!item) return null
    textRef.value = ''
    if (item.action === 'skill') {
      return {
        action: 'skill',
        name: item.skillName,
        description: item.description,
      }
    }
    if (item.action === 'clear' || item.action === 'new' || item.action === 'login') {
      return { action: item.action }
    }
    return null
  }

  return {
    open,
    items,
    highlight,
    handleKeydown,
    commit,
  }
}
