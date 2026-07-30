import { flushPromises } from '@vue/test-utils'

import Modal from '@baserow/modules/core/components/Modal'
import { TestApp } from '@baserow/test/helpers/testApp'

describe('Modal beforeClose', () => {
  let testApp

  beforeEach(() => {
    testApp = new TestApp()
  })

  afterEach(async () => {
    await testApp.afterEach()
  })

  const mountModal = (beforeClose) =>
    testApp.mount(Modal, {
      props: { beforeClose },
      slots: { default: '<div class="modal-content">Content</div>' },
    })

  test('awaits beforeClose for programmatic closing and prevents re-entry', async () => {
    let resolveClose
    const beforeClose = vi.fn(
      () =>
        new Promise((resolve) => {
          resolveClose = resolve
        })
    )
    const wrapper = await mountModal(beforeClose)
    wrapper.vm.show()

    const closePromise = wrapper.vm.hide()
    expect(wrapper.vm.open).toBe(true)
    await expect(wrapper.vm.hide()).resolves.toBe(false)
    expect(beforeClose).toHaveBeenCalledOnce()

    resolveClose(true)
    await expect(closePromise).resolves.toBe(true)
    expect(wrapper.emitted('hidden')).toHaveLength(1)
  })

  test.each(['close-button', 'escape', 'outside'])(
    'runs beforeClose for %s closing',
    async (method) => {
      const beforeClose = vi.fn().mockResolvedValue(true)
      const wrapper = await mountModal(beforeClose)
      wrapper.vm.show()
      await flushPromises()

      const modalElement = wrapper.vm.getTeleportedElement()
      if (method === 'close-button') {
        modalElement.querySelector('.modal__close').click()
      } else if (method === 'escape') {
        window.dispatchEvent(new KeyboardEvent('keyup', { key: 'Escape' }))
      } else {
        modalElement.dispatchEvent(
          new MouseEvent('mousedown', { bubbles: true })
        )
        modalElement.dispatchEvent(new MouseEvent('click', { bubbles: true }))
      }

      await flushPromises()
      expect(beforeClose).toHaveBeenCalledOnce()
      expect(wrapper.emitted('hidden')).toHaveLength(1)
    }
  )

  test('stays open when beforeClose returns false or throws', async () => {
    const returnsFalse = await mountModal(vi.fn().mockResolvedValue(false))
    returnsFalse.vm.show()
    await expect(returnsFalse.vm.hide()).resolves.toBe(false)
    expect(returnsFalse.vm.open).toBe(true)

    const throws = await mountModal(
      vi.fn().mockRejectedValue(new Error('save failed'))
    )
    throws.vm.show()
    await expect(throws.vm.hide()).resolves.toBe(false)
    expect(throws.vm.open).toBe(true)
  })

  test('keeps the existing immediate close behavior without a hook', async () => {
    const wrapper = await mountModal()
    wrapper.vm.show()

    await expect(wrapper.vm.hide()).resolves.toBe(true)
    expect(wrapper.emitted('hidden')).toHaveLength(1)
  })
})
