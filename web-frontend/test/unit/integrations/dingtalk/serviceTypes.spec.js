import { DingTalkSendMessageServiceType } from '@baserow/modules/integrations/dingtalk/serviceTypes'

describe('DingTalkSendMessageServiceType', () => {
  const serviceType = new DingTalkSendMessageServiceType({
    app: {
      $i18n: {
        t: (key) => key,
      },
    },
  })

  test.each([
    [
      { integration_id: null, message_type: 'text', text: { formula: "'x'" } },
      'serviceType.dingtalkSendMessageMissingIntegration',
    ],
    [
      { integration_id: 1, message_type: 'text', text: { formula: '' } },
      'serviceType.dingtalkSendMessageMissingMessage',
    ],
    [
      {
        integration_id: 1,
        message_type: 'markdown',
        title: { formula: '' },
        text: { formula: "'message'" },
      },
      'serviceType.dingtalkSendMessageMissingTitle',
    ],
  ])('reports invalid service configuration', (service, expected) => {
    expect(serviceType.getErrorMessage({ service })).toBe(expected)
  })
})
