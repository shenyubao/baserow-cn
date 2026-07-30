<template>
  <div
    class="rich-text-editor__slash-command-list"
    role="listbox"
    @mousedown.prevent
  >
    <button
      v-for="(item, index) in items"
      :key="item.id"
      ref="items"
      type="button"
      role="option"
      class="rich-text-editor__slash-command-list-item"
      :class="{
        'rich-text-editor__slash-command-list-item--selected':
          index === selectedIndex,
      }"
      :aria-selected="index === selectedIndex"
      @mouseenter="selectedIndex = index"
      @click.stop.prevent="selectItem(index)"
    >
      <i
        class="rich-text-editor__slash-command-list-item-icon"
        :class="item.icon"
      ></i>
      <span>{{ item.label }}</span>
    </button>
    <div
      v-if="items.length === 0"
      class="rich-text-editor__slash-command-list-empty"
    >
      {{ $t('richTextEditorSlashCommands.noResults') }}
    </div>
  </div>
</template>

<script>
export default {
  props: {
    items: {
      type: Array,
      required: true,
    },
    command: {
      type: Function,
      required: true,
    },
    query: {
      type: String,
      required: true,
    },
  },
  data() {
    return {
      selectedIndex: 0,
    }
  },
  watch: {
    query() {
      this.selectedIndex = 0
    },
    items() {
      if (this.selectedIndex >= this.items.length) {
        this.selectedIndex = Math.max(0, this.items.length - 1)
      }
    },
  },
  methods: {
    onKeyDown({ event }) {
      if (event.key === 'ArrowUp') {
        event.preventDefault()
        if (this.items.length > 0) {
          this.selectedIndex = Math.max(0, this.selectedIndex - 1)
          this.scrollSelectedIntoView()
        }
        return true
      }
      if (event.key === 'ArrowDown') {
        event.preventDefault()
        if (this.items.length > 0) {
          this.selectedIndex = Math.min(
            this.items.length - 1,
            this.selectedIndex + 1
          )
          this.scrollSelectedIntoView()
        }
        return true
      }
      if (event.key === 'Enter' || event.key === 'Tab') {
        event.preventDefault()
        event.stopPropagation()
        if (this.items.length > 0) {
          this.selectItem(this.selectedIndex)
        }
        return true
      }
      return false
    },
    scrollSelectedIntoView() {
      this.$nextTick(() => {
        this.$refs.items?.[this.selectedIndex]?.scrollIntoView({
          behavior: 'auto',
          block: 'nearest',
        })
      })
    },
    selectItem(index) {
      const item = this.items[index]
      if (item) {
        this.command(item)
      }
    },
  },
}
</script>
