<template>
  <div class="assistant__input">
    <div class="assistant__input-status" :class="{ 'is-running': isRunning }">
      <i class="iconoir-sparks assistant__input-status-icon"></i>
      <span v-if="!isRunning" class="assistant__status-message">
        {{ $t('assistantInputMessage.statusWaiting') }}
      </span>
      <span v-else class="assistant__status-message">
        {{ runningMessage || $t('assistant.statusThinking') }}
      </span>
    </div>
    <div class="assistant__input-section" :class="{ 'is-running': isRunning }">
      <div class="assistant__input-wrapper has-context">
        <AssistantUiContext :ui-context="uiContext" />

        <textarea
          ref="textarea"
          v-model="currentMessage"
          class="assistant__input-textarea"
          :placeholder="$t('assistantInputMessage.placeholder')"
          :rows="minRows"
          :aria-expanded="isMenuOpen"
          :aria-controls="menuId"
          :aria-activedescendant="ariaActiveId"
          @input="adjustHeight"
          @keydown="handleKeydown"
        ></textarea>

        <AssistantSlashCommandMenu
          v-if="isMenuOpen"
          :id="menuId"
          :items="items"
          :highlight="highlight"
          @select="onMenuSelect"
          @hover="onMenuHover"
        />

        <button
          class="assistant__send-button"
          :class="{
            'assistant__send-button--disabled':
              (!currentMessage.trim() && !isRunning) || isCancelling,
            'assistant__send-button--is-running': isRunning,
            'assistant__send-button--is-cancelling': isCancelling,
          }"
          :disabled="(!currentMessage.trim() && !isRunning) || isCancelling"
          :title="
            isRunning
              ? $t('assistantInputMessage.stop')
              : $t('assistantInputMessage.send')
          "
          @click="handleButtonClick"
        >
          <i v-if="!isRunning" class="iconoir-arrow-up"></i>
          <i v-else class="iconoir-square assistant__send-button-icon-stop"></i>
        </button>
      </div>
    </div>
  </div>
</template>

<script>
import { mapGetters } from 'vuex'

import AssistantUiContext from '@baserow_enterprise/components/assistant/AssistantUiContext'
import AssistantSlashCommandMenu from '@baserow_enterprise/components/assistant/AssistantSlashCommandMenu'
import { useSlashCommandMenu } from '@baserow_enterprise/composables/useSlashCommandMenu'

export default {
  name: 'AssistantInputMessage',
  emits: ['cancel-message', 'send-message'],
  components: {
    AssistantUiContext,
    AssistantSlashCommandMenu,
  },
  props: {
    uiContext: {
      type: Object,
      default: () => ({}),
    },
    isRunning: {
      type: Boolean,
      default: false,
    },
    isCancelling: {
      type: Boolean,
      default: false,
    },
    runningMessage: {
      type: String,
      default: '',
    },
  },
  data() {
    return {
      currentMessage: '',
      minRows: 1,
      maxRows: 6,
      menuId: 'assistant__slash-menu',
    }
  },
  computed: {
    ...mapGetters({
      availableSkills: 'assistant/getAvailableSkills',
    }),
    items() {
      return this._menu ? this._menu.items.value : []
    },
    highlight() {
      return this._menu ? this._menu.highlight.value : 0
    },
    isMenuOpen() {
      return this._menu ? this._menu.open.value : false
    },
    ariaActiveId() {
      if (!this.isMenuOpen) return null
      const selected = this.items[this.highlight]
      return selected ? `assistant__slash-menu-item-${selected.id}` : null
    },
  },
  created() {
    this._menu = useSlashCommandMenu({
      textRef: this.currentMessageRef,
      getAvailableSkills: () => this.availableSkills || [],
    })
  },
  setup() {
    return {
      currentMessageRef: { value: '' },
    }
  },
  watch: {
    currentMessage(value) {
      this.currentMessageRef.value = value
      this.adjustHeight()
    },
  },
  mounted() {
    this.currentMessageRef.value = this.currentMessage
    this.calculateLineHeight()
    this.adjustHeight()
  },
  beforeUnmount() {
    this._menu = null
  },
  methods: {
    setCurrentMessage(message) {
      this.currentMessage = message
      this.currentMessageRef.value = message
      this.$nextTick(() => {
        this.calculateLineHeight()
        this.adjustHeight()
        this.$refs.textarea.focus()
      })
    },
    handleKeydown(event) {
      if (this._menu && this._menu.handleKeydown(event)) {
        return
      }
      if (event.key === 'Enter' && !event.shiftKey) {
        event.preventDefault()
        if (!this.isRunning) this.sendMessage()
      }
    },
    onMenuHover(index) {
      if (this._menu) this._menu.highlight.value = index
    },
    onMenuSelect(item) {
      this._commitAndSend(item)
    },
    _commitAndSend(item) {
      const result = this._menu ? this._menu.commit(item) : null
      if (!result) return
      if (result.action === 'skill') {
        this.sendMessage({ content: result.name, skills: [result.name] })
      } else if (result.action === 'clear') {
        this.$store.dispatch('assistant/clearChat')
      } else if (result.action === 'new') {
        this.$store.dispatch('assistant/createChat')
      } else if (result.action === 'login') {
        if (this.$router) {
          const target = this.$router.resolve({ name: 'dingtalk-login' })
          if (target) window.location.assign(target.href)
        }
      }
    },
    handleButtonClick() {
      if (this.isRunning) {
        this.cancelMessage()
      } else {
        this.sendMessage()
      }
    },
    sendMessage(payload) {
      if (typeof payload === 'string') {
        payload = { content: payload, skills: [] }
      }
      const text = (payload && payload.content != null
        ? payload.content
        : this.currentMessage
      ).trim()
      const skills = (payload && payload.skills) || []
      if (!text && skills.length === 0) return
      if (this.isRunning) return

      this.$emit('send-message', {
        content: text || (skills[0] ? `/${skills[0]}` : ''),
        skills,
      })
      this.clear()
    },
    cancelMessage() {
      if (!this.isRunning || this.isCancelling) return
      this.$emit('cancel-message')
    },
    calculateLineHeight() {
      const textarea = this.$refs.textarea
      if (!textarea) return
      const computedStyle = window.getComputedStyle(textarea)
      this.lineHeight = parseInt(computedStyle.lineHeight) || 24
    },
    adjustHeight() {
      const textarea = this.$refs.textarea
      if (!textarea) return
      textarea.style.height = 'auto'
      const scrollHeight = textarea.scrollHeight
      const minHeight = this.lineHeight * this.minRows
      const maxHeight = this.lineHeight * this.maxRows
      const newHeight = Math.max(minHeight, Math.min(scrollHeight, maxHeight))
      textarea.style.height = newHeight + 'px'
      textarea.style.overflowY = scrollHeight > maxHeight ? 'auto' : 'hidden'
    },
    clear() {
      this.currentMessage = ''
      this.currentMessageRef.value = ''
      this.$nextTick(this.adjustHeight)
    },
  },
}
</script>
