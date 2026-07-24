import { IntegrationType } from '@baserow/modules/core/integrationTypes'
import dingtalkIntegration from '@baserow/modules/integrations/dingtalk/assets/images/dingtalk.svg?url'
import DingTalkCustomRobotForm from '@baserow/modules/integrations/dingtalk/components/integrations/DingTalkCustomRobotForm'

export class DingTalkCustomRobotIntegrationType extends IntegrationType {
  static getType() {
    return 'dingtalk_custom_robot'
  }

  get name() {
    return this.app.$i18n.t('integrationType.dingtalkCustomRobot')
  }

  get image() {
    return dingtalkIntegration
  }

  getSummary(integration) {
    return integration.webhook_url
      ? this.app.$i18n.t('dingtalkCustomRobotIntegrationType.configuredSummary')
      : this.app.$i18n.t(
          'dingtalkCustomRobotIntegrationType.notConfiguredSummary'
        )
  }

  get formComponent() {
    return DingTalkCustomRobotForm
  }

  getDefaultValues() {
    return { webhook_url: '', secret: '' }
  }

  getOrder() {
    return 11
  }
}
