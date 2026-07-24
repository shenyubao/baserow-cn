import { TestApp } from '@baserow/test/helpers/testApp'
import DingTalkCustomRobotForm from '@baserow/modules/integrations/dingtalk/components/integrations/DingTalkCustomRobotForm'
import DingTalkSendMessageServiceForm from '@baserow/modules/integrations/dingtalk/components/services/DingTalkSendMessageServiceForm'

describe('DingTalk integration forms', () => {
  let testApp = null

  beforeEach(() => {
    testApp = new TestApp()
  })

  afterEach(async () => {
    await testApp.afterEach()
  })

  test('validates the custom robot webhook', async () => {
    const wrapper = await testApp.mount(DingTalkCustomRobotForm, {
      props: { application: { id: 1 } },
    })
    const webhook = wrapper.find('input')

    await webhook.setValue('https://example.com/robot')
    await webhook.trigger('blur')

    expect(wrapper.find('.control__messages--error').exists()).toBe(true)
  })

  test('shows Markdown and mention fields conditionally', async () => {
    const wrapper = await testApp.mount(DingTalkSendMessageServiceForm, {
      props: { application: { id: 1 } },
    })

    expect(wrapper.text()).not.toContain(
      'dingtalkSendMessageServiceForm.titleLabel'
    )
    expect(wrapper.text()).toContain(
      'dingtalkSendMessageServiceForm.baserowUsersLabel'
    )

    const dropdowns = wrapper.findAllComponents({ name: 'Dropdown' })
    const messageTypeDropdown = dropdowns.at(1)
    await messageTypeDropdown.find('.dropdown__selected').trigger('click')
    await messageTypeDropdown
      .find('.select__items > .select__item:nth-child(2) .select__item-link')
      .trigger('click')

    expect(wrapper.text()).toContain(
      'dingtalkSendMessageServiceForm.titleLabel'
    )

    await wrapper.findComponent({ name: 'Checkbox' }).trigger('click')
    expect(wrapper.text()).not.toContain(
      'dingtalkSendMessageServiceForm.baserowUsersLabel'
    )
  })
})
