<template>
  <form @submit.prevent>
    <Alert v-if="!values.integration_id" type="info-neutral">
      <p>{{ $t('dingtalkSendMessageServiceForm.alertMessage') }}</p>
    </Alert>
    <FormGroup
      :label="$t('dingtalkSendMessageServiceForm.integrationLabel')"
      small-label
      required
      class="margin-bottom-2"
    >
      <IntegrationDropdown
        v-model="values.integration_id"
        :application="application"
        :integrations="integrations"
        :integration-type="integrationType"
      />
    </FormGroup>
    <FormGroup
      :label="$t('dingtalkSendMessageServiceForm.messageTypeLabel')"
      small-label
      required
      class="margin-bottom-2"
    >
      <Dropdown v-model="values.message_type">
        <DropdownItem
          :name="$t('dingtalkSendMessageServiceForm.messageTypeText')"
          value="text"
        />
        <DropdownItem
          :name="$t('dingtalkSendMessageServiceForm.messageTypeMarkdown')"
          value="markdown"
        />
      </Dropdown>
    </FormGroup>
    <FormGroup
      v-if="values.message_type === 'markdown'"
      :label="$t('dingtalkSendMessageServiceForm.titleLabel')"
      small-label
      required
      class="margin-bottom-2"
    >
      <InjectedFormulaInput
        v-model="values.title"
        :placeholder="$t('dingtalkSendMessageServiceForm.titlePlaceholder')"
      />
    </FormGroup>
    <FormGroup
      :label="$t('dingtalkSendMessageServiceForm.messageLabel')"
      small-label
      required
      class="margin-bottom-2"
    >
      <InjectedFormulaInput
        v-model="values.text"
        :placeholder="$t('dingtalkSendMessageServiceForm.messagePlaceholder')"
        textarea
      />
    </FormGroup>
    <FormGroup class="margin-bottom-2">
      <Checkbox v-model="values.is_at_all">
        {{ $t('dingtalkSendMessageServiceForm.atAllLabel') }}
      </Checkbox>
    </FormGroup>
    <template v-if="!values.is_at_all">
      <FormGroup
        :label="$t('dingtalkSendMessageServiceForm.baserowUsersLabel')"
        :helper-text="$t('dingtalkSendMessageServiceForm.baserowUsersHelp')"
        small-label
        class="margin-bottom-2"
      >
        <InjectedFormulaInput
          v-model="values.baserow_user_ids"
          :placeholder="
            $t('dingtalkSendMessageServiceForm.baserowUsersPlaceholder')
          "
        />
      </FormGroup>
      <FormGroup
        :label="$t('dingtalkSendMessageServiceForm.mobilesLabel')"
        small-label
        class="margin-bottom-2"
      >
        <InjectedFormulaInput
          v-model="values.at_mobiles"
          :placeholder="$t('dingtalkSendMessageServiceForm.mobilesPlaceholder')"
        />
      </FormGroup>
      <FormGroup
        :label="$t('dingtalkSendMessageServiceForm.userIdsLabel')"
        small-label
      >
        <InjectedFormulaInput
          v-model="values.at_user_ids"
          :placeholder="$t('dingtalkSendMessageServiceForm.userIdsPlaceholder')"
        />
      </FormGroup>
    </template>
  </form>
</template>

<script>
import form from '@baserow/modules/core/mixins/form'
import Checkbox from '@baserow/modules/core/components/Checkbox'
import InjectedFormulaInput from '@baserow/modules/core/components/formula/InjectedFormulaInput'
import IntegrationDropdown from '@baserow/modules/core/components/integrations/IntegrationDropdown'
import { DingTalkCustomRobotIntegrationType } from '@baserow/modules/integrations/dingtalk/integrationTypes'

export default {
  name: 'DingTalkSendMessageServiceForm',
  components: { Checkbox, InjectedFormulaInput, IntegrationDropdown },
  mixins: [form],
  props: {
    application: {
      type: Object,
      required: true,
    },
  },
  data() {
    return {
      allowedValues: [
        'integration_id',
        'message_type',
        'title',
        'text',
        'baserow_user_ids',
        'at_mobiles',
        'at_user_ids',
        'is_at_all',
      ],
      values: {
        integration_id: null,
        message_type: 'text',
        title: {},
        text: {},
        baserow_user_ids: {},
        at_mobiles: {},
        at_user_ids: {},
        is_at_all: false,
      },
    }
  },
  computed: {
    integrationType() {
      return this.$registry.get(
        'integration',
        DingTalkCustomRobotIntegrationType.getType()
      )
    },
    integrations() {
      const allIntegrations = this.$store.getters[
        'integration/getIntegrations'
      ](this.application)
      return allIntegrations.filter(
        (integration) => integration.type === this.integrationType.type
      )
    },
  },
}
</script>
