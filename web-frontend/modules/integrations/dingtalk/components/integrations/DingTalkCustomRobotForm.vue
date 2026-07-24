<template>
  <div>
    <FormGroup
      required
      :label="$t('dingtalkCustomRobotForm.webhookLabel')"
      small-label
      class="margin-bottom-2"
      :error-message="getFirstErrorMessage('webhook_url')"
    >
      <FormInput
        v-model="v$.values.webhook_url.$model"
        :placeholder="$t('dingtalkCustomRobotForm.webhookPlaceholder')"
        @blur="v$.values.webhook_url.$touch"
      />
    </FormGroup>
    <FormGroup
      :label="$t('dingtalkCustomRobotForm.secretLabel')"
      small-label
      class="margin-bottom-2"
      :helper-text="$t('dingtalkCustomRobotForm.secretHelp')"
    >
      <FormInput
        v-model="values.secret"
        type="password"
        :placeholder="$t('dingtalkCustomRobotForm.secretPlaceholder')"
      />
    </FormGroup>
    <Alert type="info-neutral">
      {{ $t('dingtalkCustomRobotForm.setupHelp') }}
    </Alert>
  </div>
</template>

<script>
import form from '@baserow/modules/core/mixins/form'
import { useVuelidate } from '@vuelidate/core'
import { helpers, required } from '@vuelidate/validators'

export default {
  name: 'DingTalkCustomRobotForm',
  mixins: [form],
  props: {
    application: {
      type: Object,
      required: true,
    },
  },
  setup() {
    return { v$: useVuelidate() }
  },
  data() {
    return {
      values: { webhook_url: '', secret: '' },
      allowedValues: ['webhook_url', 'secret'],
    }
  },
  validations() {
    return {
      values: {
        webhook_url: {
          required,
          validWebhook: helpers.withMessage(
            this.$t('dingtalkCustomRobotForm.invalidWebhook'),
            (value) =>
              !value ||
              /^https:\/\/oapi\.dingtalk\.com\/robot\/send\?.*access_token=/.test(
                value
              )
          ),
        },
      },
    }
  },
}
</script>
