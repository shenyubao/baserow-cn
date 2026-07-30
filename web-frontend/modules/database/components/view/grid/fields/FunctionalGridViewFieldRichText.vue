<template>
  <div class="grid-view__cell grid-field-rich-text__cell">
    <button
      type="button"
      class="grid-field-rich-text__document"
      :class="{
        'grid-field-rich-text__document--empty': !hasDocumentContent,
      }"
      @click.stop.prevent="openDocument"
    >
      <i class="iconoir-page-edit grid-field-rich-text__document-icon"></i>
      <span class="grid-field-rich-text__document-title">
        {{ documentBlockTitle }}
      </span>
      <i
        class="iconoir-nav-arrow-right grid-field-rich-text__document-open-icon"
      ></i>
    </button>
  </div>
</template>

<script>
import { getRichTextDocumentTitle } from '@baserow/modules/core/editor/markdown'

export default {
  name: 'FunctionalGridViewFieldRichText',
  props: {
    field: {
      type: Object,
      required: true,
    },
    value: {
      type: String,
      default: '',
    },
  },
  computed: {
    hasDocumentContent() {
      return Boolean(`${this.value || ''}`.trim())
    },
    documentBlockTitle() {
      const title = getRichTextDocumentTitle(this.value)
      if (title) {
        return title
      }
      return this.$t(
        this.hasDocumentContent
          ? 'richTextDocument.untitled'
          : 'richTextDocument.empty'
      )
    },
  },
  methods: {
    openDocument() {
      const parent = this.$parent
      parent?.selectCell(this.field.id)
      parent?.$nextTick(() => {
        parent?.$refs.selectedField?.openDocument()
      })
    },
  },
}
</script>
