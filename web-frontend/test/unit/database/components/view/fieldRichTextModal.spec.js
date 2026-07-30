import { flushPromises } from '@vue/test-utils'

import { TestApp } from '@baserow/test/helpers/testApp'
import FieldRichTextModal from '@baserow/modules/database/components/view/FieldRichTextModal'
import RichTextEditor from '@baserow/modules/core/components/editor/RichTextEditor'

describe('FieldRichTextModal', () => {
  let testApp

  beforeEach(() => {
    testApp = new TestApp()
  })

  afterEach(async () => {
    await testApp.afterEach()
  })

  test('does not render the floating block menu', async () => {
    const wrapper = await testApp.mount(FieldRichTextModal, {
      props: {
        field: { id: 1, name: 'Notes' },
        modelValue: 'Hello',
      },
    })

    wrapper.vm.toggle()
    await flushPromises()
    await new Promise((resolve) => setTimeout(resolve))

    const floatingMenu = document.querySelector(
      '.rich-text-editor__floating-menu'
    )

    expect(floatingMenu).toBeNull()
  })

  test('renders save states and exposes retry after a failure', async () => {
    const wrapper = await testApp.mount(FieldRichTextModal, {
      props: {
        field: { id: 1, name: 'Notes' },
        modelValue: 'Hello',
        saveState: 'error',
      },
    })

    wrapper.vm.toggle()
    await flushPromises()

    expect(wrapper.find('.rich-text-modal__save-status').text()).toContain(
      'richTextDocument.saveState.error'
    )
    await wrapper.find('.rich-text-modal__retry').trigger('click')
    expect(wrapper.emitted('retry')).toHaveLength(1)
  })

  test('keeps the editor viewable but non-editable for read-only users', async () => {
    const wrapper = await testApp.mount(FieldRichTextModal, {
      props: {
        field: { id: 1, name: 'Notes' },
        modelValue: 'Hello',
        readOnly: true,
      },
    })

    wrapper.vm.toggle()
    await flushPromises()

    expect(wrapper.findComponent(RichTextEditor).props('editable')).toBe(false)
    expect(wrapper.find('.rich-text-modal__save-status').exists()).toBe(false)
  })
})
