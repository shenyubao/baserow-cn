<template>
  <div
    ref="cell"
    class="grid-view__cell grid-field-rich-text__cell active"
    @contextmenu="stopContextIfEditing($event)"
  >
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
    <FieldRichTextModal
      ref="expandedModal"
      v-model="richCopy"
      :field="field"
      :error="getModalError()"
      :mentionable-users="workspace ? workspace.users : null"
      :read-only="readOnly"
      :save-state="saveState"
      :before-close="beforeModalClose"
      @hidden="onExpandedModalHidden"
      @retry="retrySave"
    />
  </div>
</template>

<script>
import gridField from '@baserow/modules/database/mixins/gridField'
import gridFieldInput from '@baserow/modules/database/mixins/gridFieldInput'
import FieldRichTextModal from '@baserow/modules/database/components/view/FieldRichTextModal'
import { getRichTextDocumentTitle } from '@baserow/modules/core/editor/markdown'

const AUTOSAVE_DELAY_MS = 1500

export default {
  components: { FieldRichTextModal },
  mixins: [gridField, gridFieldInput],
  emits: ['add-keep-alive', 'remove-keep-alive', 'update'],
  data() {
    return {
      richCopy: '',
      saveState: 'saved',
      lastSavedValue: '',
      activeSaveValue: null,
      saveLoopPromise: null,
      saveTimer: null,
      hasLocalChanges: false,
      syncingRichCopy: false,
      ownSaveValues: [],
    }
  },
  computed: {
    workspace() {
      return this.$store.getters['workspace/get'](this.workspaceId)
    },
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
  watch: {
    value: {
      handler(value) {
        const normalizedValue = value || ''
        if (!this.opened) {
          this.setRichCopy(normalizedValue)
          this.lastSavedValue = normalizedValue
          return
        }

        const ownSaveIndex = this.ownSaveValues.indexOf(normalizedValue)
        if (ownSaveIndex !== -1) {
          this.ownSaveValues.splice(ownSaveIndex, 1)
          return
        }

        if (!this.hasLocalChanges && this.saveLoopPromise === null) {
          this.setRichCopy(normalizedValue)
          this.lastSavedValue = normalizedValue
        }
      },
      immediate: true,
    },
    richCopy() {
      if (!this.opened || this.readOnly || this.syncingRichCopy) {
        return
      }
      this.hasLocalChanges = true
      this.saveState = this.saveLoopPromise ? 'saving' : 'dirty'
      this.scheduleAutosave()
    },
  },
  beforeUnmount() {
    this.clearAutosaveTimer()
  },
  methods: {
    setRichCopy(value) {
      this.syncingRichCopy = true
      this.richCopy = value || ''
      this.$nextTick(() => {
        this.syncingRichCopy = false
      })
    },
    openDocument() {
      if (this.isModalOpen()) {
        return
      }
      this.clearAutosaveTimer()
      this.lastSavedValue = this.value || ''
      this.ownSaveValues = []
      this.hasLocalChanges = false
      this.saveState = 'saved'
      this.$emit('add-keep-alive')
      this.opened = true
      this.editing = !this.readOnly
      this.setRichCopy(this.lastSavedValue)
      this.$nextTick(() => this.$refs.expandedModal.show())
    },
    edit(value = null, event = null) {
      if (value === '' && event?.type === 'keydown' && event.key !== 'Enter') {
        return
      }
      this.openDocument()
    },
    isModalOpen() {
      return this.$refs.expandedModal?.isOpen() ?? false
    },
    getCurrentMarkdown() {
      return (
        this.$refs.expandedModal?.serializeToMarkdown() ??
        (typeof this.richCopy === 'string' ? this.richCopy : '')
      )
    },
    getModalError() {
      return this.isModalOpen()
        ? this.getValidationError(this.getCurrentMarkdown())
        : null
    },
    scheduleAutosave() {
      this.clearAutosaveTimer()
      this.saveTimer = setTimeout(() => {
        this.saveTimer = null
        this.saveLatestValue()
      }, AUTOSAVE_DELAY_MS)
    },
    clearAutosaveTimer() {
      if (this.saveTimer !== null) {
        clearTimeout(this.saveTimer)
        this.saveTimer = null
      }
    },
    emitSave(value, oldValue) {
      return new Promise((resolve) => {
        let settled = false
        const settle = (success) => {
          if (!settled) {
            settled = true
            resolve(success)
          }
        }
        this.$emit('update', value, oldValue, {
          onSuccess: () => settle(true),
          onError: () => settle(false),
        })
      })
    },
    async runSaveLoop() {
      while (this.isModalOpen()) {
        const value = this.getCurrentMarkdown()
        if (this.getValidationError(value) !== null) {
          this.saveState = 'dirty'
          return false
        }
        if (value === this.lastSavedValue) {
          this.hasLocalChanges = false
          this.saveState = 'saved'
          return true
        }

        this.saveState = 'saving'
        this.activeSaveValue = value
        this.ownSaveValues.push(value)
        if (this.ownSaveValues.length > 20) {
          this.ownSaveValues.shift()
        }
        const success = await this.emitSave(value, this.lastSavedValue)
        this.activeSaveValue = null

        if (!success) {
          this.clearAutosaveTimer()
          this.hasLocalChanges = true
          this.saveState = 'error'
          return false
        }

        this.lastSavedValue = value
        const latestValue = this.getCurrentMarkdown()
        if (latestValue === this.lastSavedValue) {
          this.hasLocalChanges = false
          this.saveState = 'saved'
          return true
        }
        this.clearAutosaveTimer()
        this.hasLocalChanges = true
      }
      return true
    },
    saveLatestValue() {
      this.clearAutosaveTimer()
      if (this.readOnly) {
        return Promise.resolve(true)
      }
      if (this.saveLoopPromise !== null) {
        return this.saveLoopPromise
      }

      this.saveLoopPromise = this.runSaveLoop().finally(() => {
        this.saveLoopPromise = null
      })
      return this.saveLoopPromise
    },
    retrySave() {
      this.saveState = 'dirty'
      return this.saveLatestValue()
    },
    async beforeModalClose() {
      this.clearAutosaveTimer()
      if (this.readOnly) {
        return true
      }
      return await this.saveLatestValue()
    },
    onExpandedModalHidden() {
      this.clearAutosaveTimer()
      this.opened = false
      this.editing = false
      this.hasLocalChanges = false
      this.saveState = 'saved'
      this.activeSaveValue = null
      this.saveLoopPromise = null
      this.ownSaveValues = []
      this.setRichCopy(this.value || '')
      this.lastSavedValue = this.value || ''
      this.$emit('remove-keep-alive')
    },
    cancel() {
      if (this.isModalOpen()) {
        return
      }
      return this.$super(gridFieldInput).cancel()
    },
    beforeUnSelect() {
      if (this.isModalOpen()) {
        document.body.removeEventListener('keydown', this.keydownListener)
        return
      }
      return this.$super(gridFieldInput).beforeUnSelect()
    },
    onPaste() {
      return this.isModalOpen()
    },
    canKeyDown() {
      return !this.isModalOpen()
    },
    canSelectNext() {
      return !this.isModalOpen()
    },
    canSaveByPressingEnter() {
      return false
    },
    canUnselectByClickingOutside() {
      return !this.isModalOpen()
    },
  },
}
</script>
