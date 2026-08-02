<template>
  <ul
    class="assistant__slash-menu"
    role="listbox"
    :aria-label="$t('assistantSlashCommand.label')"
    @mousedown.prevent
  >
    <li
      v-for="(section, sIndex) in sections"
      :key="section.id"
      class="assistant__slash-menu-section"
    >
      <div class="assistant__slash-menu-section-title">
        {{ $t(section.titleKey) }}
      </div>
      <button
        v-for="item in section.items"
        :key="item.id"
        type="button"
        role="option"
        class="assistant__slash-menu-item"
        :class="{
          'is-selected': item.id === selectedItemId,
        }"
        :aria-selected="item.id === selectedItemId"
        :id="`assistant__slash-menu-item-${item.id}`"
        @mouseenter="$emit('hover', item.index)"
        @click.stop.prevent="$emit('select', item.payload)"
      >
        <i v-if="item.icon" :class="item.icon" aria-hidden="true"></i>
        <span class="assistant__slash-menu-item-name">{{ item.name }}</span>
        <span class="assistant__slash-menu-item-description">{{
          item.description
        }}</span>
      </button>
    </li>
  </ul>
</template>

<script>
export default {
  name: 'AssistantSlashCommandMenu',
  props: {
    items: { type: Array, required: true },
    highlight: { type: Number, default: 0 },
  },
  emits: ['select', 'hover'],
  computed: {
    decorated() {
      return this.items.map((item, index) => ({ ...item, index }))
    },
    selectedItemId() {
      const selected = this.decorated[this.highlight]
      return selected ? selected.id : null
    },
    sections() {
      const groups = { builtIn: [], skills: [] }
      for (const item of this.decorated) {
        const group = item.action === 'skill' ? 'skills' : 'builtIn'
        groups[group].push(item)
      }
      const out = []
      if (groups.builtIn.length) {
        out.push({
          id: 'builtIn',
          titleKey: 'assistantSlashCommand.section.builtIn',
          items: groups.builtIn,
        })
      }
      if (groups.skills.length) {
        out.push({
          id: 'skills',
          titleKey: 'assistantSlashCommand.section.skills',
          items: groups.skills,
        })
      }
      return out
    },
  },
}
</script>
