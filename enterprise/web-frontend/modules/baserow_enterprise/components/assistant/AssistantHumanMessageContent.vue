<template>
  <div class="assistant__message-text">
    <template v-for="(part, idx) in parts" :key="idx">
      <AssistantSkillChip
        v-if="part.kind === 'skill'"
        :name="part.value"
      />
      <template v-else>{{ part.value }}</template>
    </template>
  </div>
</template>

<script>
import AssistantSkillChip from '@baserow_enterprise/components/assistant/AssistantSkillChip.vue'

export default {
  name: 'AssistantHumanMessageContent',
  components: { AssistantSkillChip },
  props: {
    message: { type: Object, required: true },
  },
  computed: {
    skills() {
      const artifacts = this.message && this.message.artifacts
      if (artifacts && Array.isArray(artifacts.skills)) return artifacts.skills
      if (Array.isArray(this.message && this.message.skills)) {
        return this.message.skills
      }
      return []
    },
    parts() {
      const text = (this.message && this.message.content) || ''
      const skills = this.skills
      if (!skills.length) return [{ kind: 'text', value: text }]
      const out = []
      let remaining = text
      for (const name of skills) {
        const token = `/${name}`
        const idx = remaining.indexOf(token)
        if (idx === -1) continue
        if (idx > 0) out.push({ kind: 'text', value: remaining.slice(0, idx) })
        out.push({ kind: 'skill', value: name })
        remaining = remaining.slice(idx + token.length)
      }
      if (remaining) out.push({ kind: 'text', value: remaining })
      return out
    },
  },
}
</script>
