<template>
  <Modal
    ref="modal"
    :full-height="true"
    :content-padding="false"
    :right="true"
    :can-close="!error"
    :before-close="beforeClose"
    @show="onShow"
    @hidden="$emit('hidden', $event)"
  >
    <template #content>
      <div class="rich-text-modal">
        <div class="box__title rich-text-modal__header">
          <h2 class="row-modal__title">
            {{ field.name }}
          </h2>
          <div
            v-if="!readOnly"
            class="rich-text-modal__save-status"
            :class="`rich-text-modal__save-status--${saveState}`"
          >
            <span>{{ saveStateLabel }}</span>
            <button
              v-if="saveState === 'error'"
              type="button"
              class="rich-text-modal__retry"
              @click="$emit('retry')"
            >
              {{ $t('richTextDocument.retry') }}
            </button>
          </div>
        </div>
        <Alert v-if="error" type="error" class="rich-text-modal__alert">
          {{ error }}
        </Alert>
        <RichTextEditor
          ref="editor"
          class="rich-text-modal__editor"
          :enable-rich-text-formatting="true"
          :editable="!readOnly"
          :mentionable-users="mentionableUsers"
          :model-value="modelValue"
          :upload-file="uploadFile"
          :clipboard-markdown-resolver="resolveClipboardMarkdown"
          @update:model-value="$emit('update:modelValue', $event)"
        ></RichTextEditor>
      </div>
    </template>
  </Modal>
</template>

<script>
import RichTextEditor from '@baserow/modules/core/components/editor/RichTextEditor.vue'
import Alert from '@baserow/modules/core/components/Alert'
import modal from '@baserow/modules/core/mixins/modal'
import { getRichTextClipboardContent } from '@baserow/modules/database/utils/clipboard'

export default {
  name: 'FieldRichTextModal',
  components: { RichTextEditor, Alert },
  mixins: [modal],
  props: {
    field: {
      type: Object,
      required: true,
    },
    modelValue: {
      type: [String, Object],
      required: true,
    },
    mentionableUsers: {
      type: [Array, null],
      default: null,
    },
    error: {
      type: String,
      default: null,
    },
    readOnly: {
      type: Boolean,
      default: false,
    },
    saveState: {
      type: String,
      default: 'saved',
      validator: (value) =>
        ['saved', 'dirty', 'saving', 'error'].includes(value),
    },
    beforeClose: {
      type: Function,
      default: null,
    },
    uploadFile: {
      type: Function,
      default: null,
    },
  },
  emits: ['hidden', 'input', 'retry', 'update:modelValue'],
  computed: {
    saveStateLabel() {
      return this.$t(`richTextDocument.saveState.${this.saveState}`)
    },
  },
  watch: {
    modelValue: {
      handler(value) {
        this.richCopy = value || ''
      },
      immediate: true,
    },
  },
  methods: {
    resolveClipboardMarkdown: getRichTextClipboardContent,
    onShow() {
      if (!this.readOnly) {
        this.$nextTick(() => {
          this.$refs.editor?.focus()
        })
      }
    },
    isOpen() {
      return this.$refs.modal.isOpen()
    },
    // Editor is only mounted while open; guard for reactive validation during the transition.
    serializeToMarkdown() {
      return this.$refs.editor?.serializeToMarkdown() ?? ''
    },
  },
}
</script>
