import { TestApp } from '@baserow/test/helpers/testApp'
import AccountForm from '@baserow/modules/core/components/settings/AccountForm'

describe('AccountForm', () => {
  let testApp = null

  beforeEach(() => {
    testApp = new TestApp()
  })

  afterEach(async () => {
    await testApp.afterEach()
  })

  test('renders and submits the private phone field', async () => {
    const wrapper = await testApp.mount(AccountForm, {
      props: {
        defaultValues: {
          first_name: 'Test User',
          phone: '13800138000',
          language: 'en',
        },
      },
    })
    const inputs = wrapper.findAll('input')

    expect(inputs).toHaveLength(2)
    expect(inputs.at(1).element.value).toBe('13800138000')

    await inputs.at(1).setValue('13900139000')
    await wrapper.find('form').trigger('submit')

    expect(wrapper.emitted('submitted').at(-1)[0]).toMatchObject({
      phone: '13900139000',
    })
  })
})
