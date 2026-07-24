import {
  ServiceType,
  WorkflowActionServiceTypeMixin,
} from '@baserow/modules/core/serviceTypes'
import DingTalkSendMessageServiceForm from '@baserow/modules/integrations/dingtalk/components/services/DingTalkSendMessageServiceForm'
import dingtalkIntegration from '@baserow/modules/integrations/dingtalk/assets/images/dingtalk.svg?url'

export class DingTalkSendMessageServiceType extends WorkflowActionServiceTypeMixin(
  ServiceType
) {
  static getType() {
    return 'dingtalk_send_message'
  }

  get name() {
    return this.app.$i18n.t('serviceType.dingtalkSendMessage')
  }

  get icon() {
    return ''
  }

  get image() {
    return dingtalkIntegration
  }

  get description() {
    return this.app.$i18n.t('serviceType.dingtalkSendMessageDescription')
  }

  getErrorMessage({ service }) {
    if (service === undefined) {
      return null
    }
    if (!service.integration_id) {
      return this.app.$i18n.t(
        'serviceType.dingtalkSendMessageMissingIntegration'
      )
    }
    if (!service.text?.formula?.length) {
      return this.app.$i18n.t('serviceType.dingtalkSendMessageMissingMessage')
    }
    if (
      service.message_type === 'markdown' &&
      !service.title?.formula?.length
    ) {
      return this.app.$i18n.t('serviceType.dingtalkSendMessageMissingTitle')
    }
    return super.getErrorMessage({ service })
  }

  getDataSchema(service) {
    return service.schema
  }

  get formComponent() {
    return DingTalkSendMessageServiceForm
  }

  getOrder() {
    return 9
  }
}
