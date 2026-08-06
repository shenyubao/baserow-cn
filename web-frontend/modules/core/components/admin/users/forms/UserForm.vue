<template>
  <form @submit.prevent="submit">
    <FormGroup
      small-label
      :label="$t('userForm.fullName')"
      required
      class="margin-bottom-2"
      :error="fieldHasErrors('name')"
    >
      <FormInput
        ref="name"
        v-model="v$.values.name.$model"
        size="large"
        :error="fieldHasErrors('name')"
        @blur="v$.values.name.$touch"
      >
      </FormInput>

      <template #error>
        <span v-if="v$.values.name.required.$invalid">
          {{ $t('error.requiredField') }}
        </span>
        <span v-else-if="v$.values.name.minLength.$invalid">
          {{ $t('error.minLength', { min: 2 }) }}
        </span>
        <span v-else-if="v$.values.name.maxLength.$invalid">
          {{ $t('error.maxLength', { max: 60 }) }}
        </span>
        <span v-else-if="v$.values.name.nameIsNotEmail.$invalid">
          {{ $t('error.nameCantBeEmail') }}
        </span>
        <span v-else-if="v$.values.name.nameContainsNoUrl.$invalid">
          {{ $t('error.nameContainsUrl') }}
        </span>
      </template>
    </FormGroup>

    <FormGroup
      small-label
      :label="$t('userForm.email')"
      required
      class="margin-bottom-2"
      :error="fieldHasErrors('username')"
    >
      <FormInput
        ref="email"
        v-model="v$.values.username.$model"
        size="large"
        :error="fieldHasErrors('username')"
        @blur="v$.values.username.$touch"
      >
      </FormInput>

      <template #warning>
        <span
          v-show="
            values.username !== user.username && !v$.values.username.$invalid
          "
        >
          {{ $t('userForm.warning.changeEmail') }}
        </span>
      </template>

      <template #error>
        <span v-if="v$.values.username.required.$invalid">
          {{ $t('error.requiredField') }}
        </span>
        <span v-else-if="v$.values.username.email.$invalid">
          {{ $t('error.invalidEmail') }}
        </span>
      </template>
    </FormGroup>

    <FormGroup
      small-label
      :label="$t('userForm.isActive')"
      required
      class="margin-bottom-2"
    >
      <Checkbox
        v-model="v$.values.is_active.$model"
        :disabled="loading"
      ></Checkbox>

      <template #warning>
        <span v-show="!values.is_active">
          {{ $t('userForm.warning.inactiveUser') }}
        </span>
      </template>
    </FormGroup>

    <FormGroup small-label :label="$t('user.isStaff')" required>
      <Checkbox
        v-model="v$.values.is_staff.$model"
        :disabled="loading"
      ></Checkbox>

      <template #warning>
        <span v-show="values.is_staff">
          {{ $t('userForm.warning.userStaff') }}
        </span>
      </template>
    </FormGroup>

    <FormGroup
      small-label
      :label="$t('userForm.workspaces')"
      class="margin-top-2"
    >
      <div class="user-admin-edit__workspaces">
        <div
          v-if="selectedWorkspaces.length === 0"
          class="user-admin-edit__workspaces-empty"
        >
          {{ $t('userForm.noWorkspaces') }}
        </div>
        <div
          v-for="workspace in selectedWorkspaces"
          :key="workspace.id"
          class="user-admin-edit__workspace"
        >
          <span class="user-admin-edit__workspace-name">
            {{ workspace.name }}
          </span>
          <Badge v-if="workspace.permissions === 'ADMIN'" color="neutral">
            {{ $t('user.isWorkspaceAdmin') }}
          </Badge>
          <ButtonIcon
            type="secondary"
            size="small"
            icon="iconoir-bin"
            :disabled="loading"
            :aria-label="
              $t('userForm.removeWorkspace', { name: workspace.name })
            "
            @click.prevent="removeWorkspace(workspace.id)"
          ></ButtonIcon>
        </div>
      </div>
      <PaginatedDropdown
        ref="workspaceDropdown"
        :value="null"
        :fetch-page="fetchWorkspaces"
        :not-selected-text="$t('userForm.addWorkspace')"
        :add-empty-item="false"
        :include-display-name-in-selected-event="true"
        :disabled="loading"
        class="margin-top-1"
        @input="addWorkspace"
      ></PaginatedDropdown>
    </FormGroup>

    <FormGroup
      small-label
      :label="$t('userForm.twoFactorAuth')"
      class="margin-top-2"
    >
      <div class="user-admin-edit__two-factor">
        <Badge
          :color="twoFactorAuthEnabled ? 'green' : 'neutral'"
          :rounded="true"
        >
          {{
            twoFactorAuthEnabled
              ? twoFactorAuthProviderName
              : $t('twoFactorAuthField.disabled')
          }}
        </Badge>
        <a
          v-if="twoFactorAuthEnabled"
          class="user-admin-edit__remove-2fa"
          @click.prevent="$emit('remove-two-factor-auth')"
        >
          {{ $t('userForm.removeTwoFactorAuth') }}
        </a>
      </div>
    </FormGroup>

    <div class="actions">
      <slot></slot>
      <div class="align-right">
        <Button
          type="primary"
          size="large"
          :disabled="loading"
          :loading="loading"
        >
          {{ $t('action.save') }}</Button
        >
      </div>
    </div>
  </form>
</template>

<script>
import { useVuelidate } from '@vuelidate/core'
import { reactive } from 'vue'
import { email, maxLength, minLength, required } from '@vuelidate/validators'

import form from '@baserow/modules/core/mixins/form'
import WorkspaceAdminService from '@baserow/modules/core/services/admin/workspaces'
import PaginatedDropdown from '@baserow/modules/core/components/PaginatedDropdown'
import {
  nameContainsNoUrl,
  nameIsNotEmail,
} from '@baserow/modules/core/validators'

export default {
  name: 'UserForm',
  components: { PaginatedDropdown },
  mixins: [form],
  props: {
    user: {
      type: Object,
      required: true,
    },
    loading: {
      type: Boolean,
      required: true,
    },
  },
  emits: ['remove-two-factor-auth'],
  setup() {
    const values = reactive({
      values: {
        username: '',
        name: '',
        is_active: '',
        is_staff: '',
        workspace_ids: [],
      },
    })

    const rules = {
      values: {
        name: {
          required,
          minLength: minLength(2),
          maxLength: maxLength(60),
          nameIsNotEmail,
          nameContainsNoUrl,
        },
        username: {
          required,
          email,
        },
        is_active: {},
        is_staff: {},
        workspace_ids: {},
      },
    }

    return {
      values: values.values,
      v$: useVuelidate(rules, values, { $lazy: true }),
    }
  },
  data() {
    return {
      allowedValues: [
        'username',
        'name',
        'is_active',
        'is_staff',
        'workspace_ids',
      ],
      workspaceOptionsById: Object.fromEntries(
        this.user.workspaces.map((workspace) => [workspace.id, workspace])
      ),
    }
  },
  computed: {
    selectedWorkspaces() {
      return this.values.workspace_ids
        .map((workspaceId) => this.workspaceOptionsById[workspaceId])
        .filter((workspace) => workspace !== undefined)
    },
    twoFactorAuthEnabled() {
      return Boolean(this.user.two_factor_auth?.is_enabled)
    },
    twoFactorAuthProviderName() {
      const type = this.user.two_factor_auth?.type
      const registered = this.$registry.getAll('twoFactorAuth')
      return registered[type] ? registered[type].name : type
    },
  },
  watch: {
    user(user) {
      this.workspaceOptionsById = Object.fromEntries(
        user.workspaces.map((workspace) => [workspace.id, workspace])
      )
    },
  },
  methods: {
    fetchWorkspaces(page, search) {
      return WorkspaceAdminService(this.$client).fetchOptions(page, search)
    },
    addWorkspace({ item }) {
      if (item !== undefined && !this.values.workspace_ids.includes(item.id)) {
        this.workspaceOptionsById = {
          ...this.workspaceOptionsById,
          [item.id]: { id: item.id, name: item.value, permissions: 'MEMBER' },
        }
        this.values.workspace_ids = [...this.values.workspace_ids, item.id]
      }
      this.$refs.workspaceDropdown.reset()
    },
    removeWorkspace(workspaceId) {
      this.values.workspace_ids = this.values.workspace_ids.filter(
        (id) => id !== workspaceId
      )
    },
  },
}
</script>
