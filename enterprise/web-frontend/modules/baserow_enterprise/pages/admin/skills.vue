<template>
  <div class="layout__col-2-scroll layout__col-2-scroll--white-background">
    <div class="skills-admin">
      <header class="skills-admin__header">
        <h2 class="skills-admin__title">{{ $t('skills.title') }}</h2>
        <p class="skills-admin__subtitle">{{ $t('skills.subtitle') }}</p>
      </header>

      <div class="skills-admin__toolbar">
        <input
          v-model="search"
          class="skills-admin__search"
          type="search"
          :placeholder="$t('skills.search')"
        />
      </div>

      <div v-if="isLoading" class="skills-admin__empty">
        {{ $t('skills.loading') }}
      </div>
      <div v-else-if="filteredConfigs.length === 0" class="skills-admin__empty">
        {{ $t('skills.noUsers') }}
      </div>
      <div v-else class="skills-admin__items">
        <div
          v-for="config in filteredConfigs"
          :key="config.user_id"
          class="skills-admin__item"
        >
          <div class="skills-admin__item-user">
            <Avatar :initials="initialsOf(config)" size="medium" />
            <div class="skills-admin__item-info">
              <span class="skills-admin__username">{{ config.username }}</span>
              <span class="skills-admin__email">{{ config.email }}</span>
            </div>
          </div>
          <div class="skills-admin__item-status">
            <template v-if="config.allowlist.length">
              <span class="skills-admin__status skills-admin__status--allowlist">
                {{ $t('skills.allowlistLabel') }}
              </span>
              <span class="skills-admin__status-list">
                <span
                  v-for="name in config.allowlist"
                  :key="name"
                  class="skills-admin__status-chip"
                >
                  {{ name }}
                </span>
              </span>
            </template>
            <template v-else-if="config.denylist.length">
              <span class="skills-admin__status skills-admin__status--denylist">
                {{ $t('skills.denylistLabel') }}
              </span>
              <span class="skills-admin__status-list">
                <span
                  v-for="name in config.denylist"
                  :key="name"
                  class="skills-admin__status-chip"
                >
                  {{ name }}
                </span>
              </span>
            </template>
            <template v-else>
              <span class="skills-admin__status skills-admin__status--all">
                {{ $t('skills.allAllowed') }}
              </span>
            </template>
          </div>
          <div class="skills-admin__actions">
            <Button
              type="primary"
              size="small"
              @click="openEdit(config)"
            >
              {{ $t('skills.edit') }}
            </Button>
          </div>
        </div>
      </div>

      <SkillsEditModal
        v-if="editingConfig"
        :key="editingConfig.user_id"
        :config="editingConfig"
        :available-skills="availableSkills"
        @save="saveConfig"
        @cancel="closeEdit"
      />
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useStore } from 'vuex'
import { definePageMeta, useI18n, useHead } from '#imports'
import Avatar from '@baserow/modules/core/components/Avatar.vue'
import Button from '@baserow/modules/core/components/Button.vue'
import SkillsEditModal from '@baserow_enterprise/components/admin/skills/SkillsEditModal.vue'

definePageMeta({
  layout: 'app',
  middleware: 'staff',
})

const store = useStore()
const { t: $t } = useI18n()

useHead({ title: $t('skills.title') })

const search = ref('')
const editingConfig = ref(null)

const configs = computed(() => store.getters['skillAdmin/getConfigs'])
const availableSkills = computed(
  () => store.getters['skillAdmin/getAvailableSkills']
)
const isLoading = computed(() => store.getters['skillAdmin/isLoading'])

const filteredConfigs = computed(() => {
  const q = search.value.trim().toLowerCase()
  if (!q) return configs.value
  return configs.value.filter(
    (c) =>
      (c.username || '').toLowerCase().includes(q) ||
      (c.email || '').toLowerCase().includes(q)
  )
})

onMounted(async () => {
  await Promise.all([
    store.dispatch('skillAdmin/fetchConfigs'),
    store.dispatch('skillAdmin/fetchAvailable'),
  ])
})

function initialsOf(config) {
  const name = (config.username || config.email || '?').trim()
  return name.slice(0, 2).toUpperCase()
}

function openEdit(config) {
  editingConfig.value = config
}

function closeEdit() {
  editingConfig.value = null
}

async function saveConfig({ userId, allowlist, denylist }) {
  await store.dispatch('skillAdmin/updateConfig', {
    userId,
    allowlist,
    denylist,
  })
  closeEdit()
}
</script>
