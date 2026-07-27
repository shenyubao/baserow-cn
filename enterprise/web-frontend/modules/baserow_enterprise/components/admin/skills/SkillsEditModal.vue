<template>
  <Modal ref="modal" class="skills-admin__modal">
    <h2 class="box__title">
      {{ $t('skills.editTitle', { user: config.username || config.email }) }}
    </h2>
    <Error :error="error" />

    <p class="skills-admin__precedence">
      {{ $t('skills.precedenceHint') }}
    </p>

    <div class="skills-admin__field">
      <label class="skills-admin__field-label">
        {{ $t('skills.allowlist') }}
      </label>
      <div class="skills-admin__chips" @click="focusAllowlistInput">
        <span
          v-for="name in allowlist"
          :key="`a-${name}`"
          class="skills-admin__chip"
        >
          {{ name }}
          <button
            type="button"
            class="skills-admin__chip-remove"
            :aria-label="$t('skills.remove')"
            @click="removeFrom('allowlist', name)"
          >
            ×
          </button>
        </span>
        <input
          ref="allowlistInput"
          v-model="allowlistInput"
          class="skills-admin__chip-input"
          type="text"
          :placeholder="$t('skills.addSkill')"
          @keydown.enter.prevent="addTo('allowlist')"
          @keydown.backspace="onBackspace('allowlist')"
        />
      </div>
    </div>

    <div class="skills-admin__field">
      <label class="skills-admin__field-label">
        {{ $t('skills.denylist') }}
      </label>
      <div class="skills-admin__chips" @click="focusDenylistInput">
        <span
          v-for="name in denylist"
          :key="`d-${name}`"
          class="skills-admin__chip"
        >
          {{ name }}
          <button
            type="button"
            class="skills-admin__chip-remove"
            :aria-label="$t('skills.remove')"
            @click="removeFrom('denylist', name)"
          >
            ×
          </button>
        </span>
        <input
          ref="denylistInput"
          v-model="denylistInput"
          class="skills-admin__chip-input"
          type="text"
          :placeholder="$t('skills.addSkill')"
          @keydown.enter.prevent="addTo('denylist')"
          @keydown.backspace="onBackspace('denylist')"
        />
      </div>
    </div>

    <div class="skills-admin__available">
      <p class="skills-admin__available-title">
        {{ $t('skills.available') }}
      </p>
      <div class="skills-admin__available-list">
        <span
          v-for="skill in availableSkills"
          :key="skill.name"
          class="skills-admin__available-item"
          :class="{
            'skills-admin__available-item--disabled': isTaken(skill.name),
          }"
          :title="skill.description"
          @click="addAvailable(skill.name)"
        >
          <span class="skills-admin__available-name">{{ skill.name }}</span>
          <span v-if="skill.description" class="skills-admin__available-desc">
            — {{ skill.description }}
          </span>
        </span>
      </div>
    </div>

    <div class="skills-admin__modal-actions">
      <Button
        type="secondary"
        size="large"
        :disabled="loading"
        @click="cancel()"
      >
        {{ $t('skills.cancel') }}
      </Button>
      <Button
        type="primary"
        size="large"
        :loading="loading"
        @click="save()"
      >
        {{ $t('skills.save') }}
      </Button>
    </div>
  </Modal>
</template>

<script>
import modal from '@baserow/modules/core/mixins/modal'
import error from '@baserow/modules/core/mixins/error'
import Modal from '@baserow/modules/core/components/Modal.vue'
import Button from '@baserow/modules/core/components/Button.vue'
import Error from '@baserow/modules/core/components/Error.vue'

export default {
  name: 'SkillsEditModal',
  components: { Modal, Button, Error },
  mixins: [modal, error],
  props: {
    config: {
      type: Object,
      required: true,
    },
    availableSkills: {
      type: Array,
      default: () => [],
    },
  },
  emits: ['save', 'cancel'],
  mounted() {
    // The Modal component starts hidden by default; show it as soon as
    // we mount so the parent can just toggle `v-if` to open us.
    this.show()
  },
  data() {
    return {
      allowlist: [...(this.config.allowlist || [])],
      denylist: [...(this.config.denylist || [])],
      allowlistInput: '',
      denylistInput: '',
      loading: false,
    }
  },
  methods: {
    focusAllowlistInput() {
      this.$refs.allowlistInput?.focus()
    },
    focusDenylistInput() {
      this.$refs.denylistInput?.focus()
    },
    addTo(field) {
      const inputRef =
        field === 'allowlist' ? this.allowlistInput : this.denylistInput
      const value = inputRef.trim()
      if (!value) return
      if (this[field].includes(value)) {
        this.clearInput(field)
        return
      }
      this[field] = [...this[field], value].sort()
      this.clearInput(field)
    },
    removeFrom(field, value) {
      this[field] = this[field].filter((v) => v !== value)
    },
    clearInput(field) {
      if (field === 'allowlist') this.allowlistInput = ''
      else this.denylistInput = ''
    },
    onBackspace(field) {
      const input =
        field === 'allowlist' ? this.allowlistInput : this.denylistInput
      if (input === '' && this[field].length > 0) {
        this[field] = this[field].slice(0, -1)
      }
    },
    addAvailable(name) {
      if (this.isTaken(name)) return
      // Add to allowlist by default when nothing configured yet.
      const target =
        this.allowlist.length === 0 && this.denylist.length === 0
          ? 'allowlist'
          : 'allowlist'
      this[target] = [...this[target], name].sort()
    },
    isTaken(name) {
      return this.allowlist.includes(name) || this.denylist.includes(name)
    },
    async save() {
      this.loading = true
      this.hideError()
      try {
        this.$emit('save', {
          userId: this.config.user_id,
          allowlist: this.allowlist,
          denylist: this.denylist,
        })
      } catch (e) {
        this.handleError(e)
      } finally {
        this.loading = false
      }
    },
    cancel() {
      this.$emit('cancel')
    },
  },
}
</script>
