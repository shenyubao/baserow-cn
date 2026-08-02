<template>
  <div class="assistant__messages-list">
    <div
      v-for="(message, index) in messages"
      :key="message.id"
      class="assistant__message"
      :class="{
        'assistant__message--human': message.role === 'human',
        'assistant__message--ai': message.role === 'ai',
        'assistant__message--error': message.error,
        'assistant__message--cancelled': message.cancelled,
        'assistant__message--reasoning': message.reasoning,
      }"
    >
      <div class="assistant__message-content">
        <div class="assistant__message-bubble">
          <div
            v-if="waitingForAssistantResponse(message)"
            class="assistant__typing"
          >
            <span></span>
            <span></span>
            <span></span>
          </div>
          <template v-else>
            <div class="assistant__message-text-container">
              <span v-if="message.reasoning" class="loading"></span>
              <!-- eslint-disable vue/no-v-html -->
              <AssistantHumanMessageContent
                v-if="message.role === 'human'"
                :message="message"
              />
              <div
                v-else
                class="assistant__message-text"
                :class="{
                  'assistant__message-text--collapsed':
                    message.reasoning && !expandedReasoning[message.id],
                }"
                @click="interceptLinkClick"
                v-html="formatMessage(message.content)"
              ></div>
            </div>
            <button
              v-if="message.reasoning"
              class="assistant__reasoning-toggle"
              @click="toggleReasoning(message.id)"
            >
              <i
                class="iconoir-nav-arrow-down assistant__reasoning-chevron"
                :class="{
                  'assistant__reasoning-chevron--expanded':
                    expandedReasoning[message.id],
                }"
              ></i>
            </button>

            <AssistantMessageSources
              v-if="message.role === 'ai'"
              :sources="message.sources"
              :expanded="expandedSources[message.id] || false"
              @toggle="toggleSources(message.id)"
            />
          </template>
        </div>

        <AssistantMessageActions :message="message" />
        <div
          v-if="message.can_submit_feedback && isLastMessage(index)"
          class="assistant__disclaimer"
        >
          {{ $t('assistantMessageList.disclaimer') }}
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import MarkdownIt from 'markdown-it'
import AssistantMessageSources from './AssistantMessageSources'
import AssistantMessageActions from './AssistantMessageActions'
import AssistantHumanMessageContent from './AssistantHumanMessageContent'

const md = new MarkdownIt({
  html: false,
  linkify: true,
  typographer: true,
  breaks: false,
})

export default {
  name: 'AssistantMessageList',
  components: {
    AssistantMessageSources,
    AssistantMessageActions,
    AssistantHumanMessageContent,
  },
  props: {
    messages: {
      type: Array,
      default: () => [],
    },
  },
  data() {
    return {
      expandedSources: {},
      expandedReasoning: {},
    }
  },
  methods: {
    waitingForAssistantResponse(message) {
      return message.role === 'ai' && message.loading && !message.content
    },
    formatMessage(content) {
      if (!content) return ''
      return md.render(content)
    },
    interceptLinkClick(event) {
      const target = event.target.closest('a')
      if (!target) return
      const href = target.getAttribute('href')
      if (!href) return
      if (this.isInternalLink(href)) {
        event.preventDefault()
        this.$router.push(href)
      } else {
        window.open(href, '_blank', 'noopener,noreferrer')
        event.preventDefault()
      }
    },
    isInternalLink(href) {
      if (!href) return false
      if (href.startsWith('/')) return true
      const url = new URL(href, window.location.origin)
      return url.origin === window.location.origin
    },
    toggleSources(messageId) {
      this.expandedSources[messageId] = !this.expandedSources[messageId]
    },
    toggleReasoning(messageId) {
      this.expandedReasoning[messageId] = !this.expandedReasoning[messageId]
    },
    isLastMessage(index) {
      return index === this.messages.length - 1
    },
  },
}
</script>
