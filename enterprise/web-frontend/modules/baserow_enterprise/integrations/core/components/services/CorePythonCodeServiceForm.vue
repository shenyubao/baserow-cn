<template>
  <form @submit.prevent @keydown.enter.stop>
    <FormGroup
      small-label
      :label="$t('corePythonCodeServiceForm.runtimeImageLabel')"
      :helper-text="$t('corePythonCodeServiceForm.runtimeImageHelperText')"
      required
      class="margin-bottom-2"
    >
      <Dropdown v-model="values.runtime_image_id" size="large">
        <DropdownSection
          v-for="group in imageGroups"
          :key="group.key"
          :title="group.title"
        >
          <DropdownItem
            v-for="image in group.images"
            :key="image.id"
            :value="image.id"
            :name="`${image.name} (${image.python_version})`"
          />
        </DropdownSection>
      </Dropdown>
    </FormGroup>
    <FormGroup
      small-label
      :label="$t('coreCodeServiceForm.injectionsLabel')"
      :helper-text="$t('coreCodeServiceForm.injectionsHelperText')"
      required
      class="margin-bottom-2"
    >
      <template v-if="v$.values.injections.$model.length">
        <div class="core-code-service-form__injections-header">
          <label
            class="core-code-service-form__injection-name control__label control__label--small"
          >
            {{ $t('coreCodeServiceForm.nameLabel') }}
          </label>
          <label
            class="core-code-service-form__injection-formula control__label control__label--small"
          >
            {{ $t('coreCodeServiceForm.valueLabel') }}
          </label>
        </div>
        <div
          v-for="(injection, index) in v$.values.injections.$model"
          :key="injection.id"
          class="core-code-service-form__injection margin-bottom-1"
        >
          <div class="core-code-service-form__injection-name">
            <FormInput
              v-model="injection.name"
              :error="!!v$.values.injections.$each.$message[index]?.[0]"
              :placeholder="$t('coreCodeServiceForm.namePlaceholder')"
              @blur="v$.values.injections.$touch()"
            />
          </div>
          <div class="core-code-service-form__injection-formula">
            <InjectedFormulaInput
              v-model="injection.formula"
              :placeholder="$t('coreCodeServiceForm.valuePlaceholder')"
            />
          </div>
          <ButtonIcon icon="iconoir-bin" @click="deleteInjection(injection)" />
        </div>
      </template>
      <ButtonText
        type="secondary"
        size="small"
        icon="iconoir-plus"
        @click="createInjection"
      >
        {{ $t('coreCodeServiceForm.addInjection') }}
      </ButtonText>
    </FormGroup>
    <FormGroup
      small-label
      :label="$t('coreCodeServiceForm.codeLabel')"
      :helper-text="$t('corePythonCodeServiceForm.codeHelperText')"
      :error="fieldHasErrors('code')"
      :error-message="getFirstErrorMessage('code')"
      required
      class="margin-bottom-2"
    >
      <CodeEditor
        v-model="v$.values.code.$model"
        language="python"
        :placeholder="$t('coreCodeServiceForm.codePlaceholder')"
        :modal-title="$t('coreCodeServiceForm.codeLabel')"
      />
    </FormGroup>
    <Alert type="warning">
      {{ $t('corePythonCodeServiceForm.sideEffectWarning') }}
    </Alert>
  </form>
</template>

<script>
import form from '@baserow/modules/core/mixins/form'
import InjectedFormulaInput from '@baserow/modules/core/components/formula/InjectedFormulaInput'
import CodeEditor from '@baserow/modules/core/components/CodeEditor.vue'
import { useVuelidate } from '@vuelidate/core'
import { helpers, maxLength, required } from '@vuelidate/validators'
import { uuid } from '@baserow/modules/core/utils/string'
import PythonRunnerService from '@baserow_enterprise/services/pythonRunner'

const MAX_CODE_LENGTH = 64 * 1024

export default {
  name: 'CorePythonCodeServiceForm',
  components: { CodeEditor, InjectedFormulaInput },
  mixins: [form],
  props: {
    service: { type: Object, required: false, default: null },
    serviceType: { type: Object, required: true },
  },
  setup() {
    return { v$: useVuelidate() }
  },
  data() {
    return {
      allowedValues: ['code', 'runtime_image_id', 'injections'],
      values: { code: '', runtime_image_id: null, injections: [] },
      runtimeImages: [],
    }
  },
  computed: {
    imageGroups() {
      return [
        {
          key: 'system',
          title: this.$t('corePythonCodeServiceForm.systemImages'),
          images: this.runtimeImages.filter((image) => image.is_system),
        },
        {
          key: 'private',
          title: this.$t('corePythonCodeServiceForm.privateImages'),
          images: this.runtimeImages.filter((image) => !image.is_system),
        },
      ].filter((group) => group.images.length)
    },
  },
  async mounted() {
    const workspace = this.$store.getters['workspace/getSelected']
    if (workspace?.id) {
      const { data } = await PythonRunnerService(
        this.$client
      ).fetchRuntimeImages(workspace.id)
      this.runtimeImages = data
    }
  },
  methods: {
    getDefaultValues() {
      return this.serviceType.getDefaultValues(
        this.service,
        form.methods.getDefaultValues.call(this)
      )
    },
    createInjection() {
      this.v$.values.injections.$model.push({
        name: `value${this.v$.values.injections.$model.length + 1}`,
        formula: { formula: '', mode: 'simple' },
        id: uuid(),
      })
    },
    deleteInjection({ id }) {
      this.v$.values.injections.$model =
        this.v$.values.injections.$model.filter((value) => value.id !== id)
    },
  },
  validations() {
    const variableName = helpers.regex(/^[a-zA-Z_][a-zA-Z0-9_]*$/)
    return {
      values: {
        runtime_image_id: { required },
        code: { required, maxLength: maxLength(MAX_CODE_LENGTH) },
        injections: {
          $each: helpers.forEach({
            name: { required, maxLength: maxLength(255), variableName },
            formula: {},
          }),
        },
      },
    }
  },
}
</script>
