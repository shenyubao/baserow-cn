<template>
  <span
    class="assistant__skill-chip"
    :data-skill="name"
    :aria-label="description || name"
  >
    <span class="assistant__skill-chip-name">/{{ name }}</span>
    <button
      v-if="removable"
      type="button"
      class="assistant__skill-chip-remove"
      :aria-label="`Remove /${name} binding`"
      @click.stop.prevent="$emit('remove', name)"
    >
      <i class="iconoir-cancel" aria-hidden="true"></i>
    </button>
  </span>
</template>

<script>
export default {
  name: 'AssistantSkillChip',
  props: {
    name: { type: String, required: true },
    description: { type: String, default: '' },
    removable: { type: Boolean, default: false },
  },
  emits: ['remove'],
}
</script>
