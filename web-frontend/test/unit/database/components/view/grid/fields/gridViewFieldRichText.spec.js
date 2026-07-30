import { flushPromises } from '@vue/test-utils'

import { TestApp } from '@baserow/test/helpers/testApp'
import GridViewFieldRichText from '@baserow/modules/database/components/view/grid/fields/GridViewFieldRichText'
import FieldRichTextModal from '@baserow/modules/database/components/view/FieldRichTextModal'

const RichTextEditorStub = {
  name: 'RichTextEditor',
  props: {
    modelValue: { type: [String, Object], default: '' },
    editable: { type: Boolean, default: true },
    menuContainer: { type: [Object, Function], default: undefined },
    scrollableAreaElement: {
      type: [Object, Array, Function],
      default: null,
    },
    uploadFile: { type: Function, default: null },
  },
  emits: ['update:modelValue'],
  data() {
    return { content: this.modelValue || '' }
  },
  watch: {
    modelValue(value) {
      this.content = value || ''
    },
  },
  template: '<div class="rich-text-editor-stub"></div>',
  methods: {
    setContent(value) {
      this.content = value
      this.$emit('update:modelValue', value)
    },
    serializeToMarkdown() {
      return this.content || ''
    },
    focus() {},
    isEventTargetInside() {
      return false
    },
  },
}

describe('GridViewFieldRichText document editor', () => {
  let testApp

  const field = {
    id: 1,
    name: 'Notes',
    order: 0,
    type: 'long_text',
    primary: false,
    long_text_enable_rich_text: true,
    _: { loading: false },
  }

  beforeEach(() => {
    vi.useFakeTimers()
    testApp = new TestApp()
    const app = testApp.getApp()
    app.$config.public = {
      ...app.$config.public,
      baserowMaxFieldTextLength: 10,
    }
  })

  afterEach(async () => {
    vi.useRealTimers()
    await testApp.afterEach()
  })

  const mountComponent = (props = {}) =>
    testApp.mount(GridViewFieldRichText, {
      props: {
        field,
        value: 'hello',
        selected: true,
        readOnly: false,
        storePrefix: 'page/',
        workspaceId: 10,
        ...props,
      },
      global: { stubs: { RichTextEditor: RichTextEditorStub } },
    })

  const openDocument = async (wrapper) => {
    await wrapper.find('.grid-field-rich-text__document').trigger('click')
    await flushPromises()
  }

  const getEditor = (wrapper) =>
    wrapper.findComponent(FieldRichTextModal).findComponent(RichTextEditorStub)

  const editContent = async (wrapper, value) => {
    getEditor(wrapper).vm.setContent(value)
    await flushPromises()
  }

  const resolveSave = async (wrapper, index = -1) => {
    const saves = wrapper.emitted('update')
    const save = index === -1 ? saves.at(-1) : saves[index]
    save[2].onSuccess()
    await flushPromises()
  }

  test('renders a document block title and opens on a single click', async () => {
    const wrapper = await mountComponent({ value: '# Project **notes**' })

    expect(wrapper.find('.grid-field-rich-text__document-title').text()).toBe(
      'Project notes'
    )
    expect(wrapper.find('.rich-text-editor-stub').exists()).toBe(false)

    await openDocument(wrapper)

    expect(wrapper.vm.isModalOpen()).toBe(true)
    expect(getEditor(wrapper).exists()).toBe(true)
    expect(wrapper.emitted('add-keep-alive')).toHaveLength(1)
  })

  test('opens with Enter and F2 but ignores ordinary character replacement', async () => {
    const wrapper = await mountComponent()

    wrapper.vm.edit('', { type: 'keydown', key: 'a' })
    await flushPromises()
    expect(wrapper.vm.isModalOpen()).toBe(false)
    expect(wrapper.emitted('update')).toBeUndefined()

    wrapper.vm.edit('', { type: 'keydown', key: 'Enter' })
    await flushPromises()
    expect(wrapper.vm.isModalOpen()).toBe(true)
    document.body.dispatchEvent(
      new KeyboardEvent('keydown', { key: 'Enter', bubbles: true })
    )
    expect(wrapper.emitted('update')).toBeUndefined()

    await wrapper.vm.$refs.expandedModal.hide()
    await vi.runAllTimersAsync()
    expect(wrapper.emitted('remove-keep-alive')).toHaveLength(1)
    wrapper.vm.edit(null, { type: 'keydown', key: 'F2' })
    await flushPromises()
    expect(wrapper.vm.isModalOpen()).toBe(true)
  })

  test('autosaves once after 1.5 seconds and only sends the latest content', async () => {
    const wrapper = await mountComponent()
    await openDocument(wrapper)

    await editContent(wrapper, 'first')
    await vi.advanceTimersByTimeAsync(1000)
    await editContent(wrapper, 'latest')
    await vi.advanceTimersByTimeAsync(1499)
    expect(wrapper.emitted('update')).toBeUndefined()

    await vi.advanceTimersByTimeAsync(1)
    expect(wrapper.emitted('update')).toHaveLength(1)
    expect(wrapper.emitted('update')[0].slice(0, 2)).toEqual([
      'latest',
      'hello',
    ])

    await resolveSave(wrapper)
    expect(wrapper.vm.saveState).toBe('saved')
  })

  test('coalesces edits made while a save request is in flight', async () => {
    const wrapper = await mountComponent()
    await openDocument(wrapper)

    await editContent(wrapper, 'first')
    await vi.advanceTimersByTimeAsync(1500)
    expect(wrapper.emitted('update')).toHaveLength(1)

    await editContent(wrapper, 'second')
    await editContent(wrapper, 'latest')
    expect(wrapper.emitted('update')).toHaveLength(1)

    await resolveSave(wrapper, 0)
    expect(wrapper.emitted('update')).toHaveLength(2)
    expect(wrapper.emitted('update')[1].slice(0, 2)).toEqual([
      'latest',
      'first',
    ])

    await resolveSave(wrapper, 1)
    expect(wrapper.vm.saveState).toBe('saved')
  })

  test('does not save unchanged, read-only, or invalid content', async () => {
    const wrapper = await mountComponent()
    await openDocument(wrapper)
    await vi.advanceTimersByTimeAsync(1500)
    expect(wrapper.emitted('update')).toBeUndefined()

    await editContent(wrapper, 'x'.repeat(11))
    await vi.advanceTimersByTimeAsync(1500)
    expect(wrapper.emitted('update')).toBeUndefined()
    expect(
      wrapper
        .findComponent(FieldRichTextModal)
        .find('.rich-text-modal__alert')
        .text()
    ).toBe('fieldErrors.maxCharsExceeded')
    await expect(wrapper.vm.$refs.expandedModal.hide()).resolves.toBe(false)
    expect(wrapper.vm.isModalOpen()).toBe(true)

    const readOnlyWrapper = await mountComponent({ readOnly: true })
    await openDocument(readOnlyWrapper)
    expect(getEditor(readOnlyWrapper).props('editable')).toBe(false)
    await vi.advanceTimersByTimeAsync(1500)
    expect(readOnlyWrapper.emitted('update')).toBeUndefined()
  })

  test('keeps local edits when an optimistic prop update arrives', async () => {
    const wrapper = await mountComponent()
    await openDocument(wrapper)

    await editContent(wrapper, 'first')
    await vi.advanceTimersByTimeAsync(1500)
    await editContent(wrapper, 'latest')
    await wrapper.setProps({ value: 'first' })

    expect(getEditor(wrapper).vm.content).toBe('latest')

    await resolveSave(wrapper, 0)
    expect(wrapper.emitted('update')[1][0]).toBe('latest')
    await resolveSave(wrapper, 1)
  })

  test('shows an error, keeps the modal open, and retries explicitly', async () => {
    const wrapper = await mountComponent()
    await openDocument(wrapper)
    await editContent(wrapper, 'world')
    await vi.advanceTimersByTimeAsync(1500)
    await editContent(wrapper, 'latest')

    wrapper.emitted('update')[0][2].onError()
    await flushPromises()
    await vi.advanceTimersByTimeAsync(1500)
    expect(wrapper.vm.saveState).toBe('error')
    expect(wrapper.vm.isModalOpen()).toBe(true)
    expect(wrapper.emitted('update')).toHaveLength(1)
    expect(
      wrapper
        .findComponent(FieldRichTextModal)
        .find('.rich-text-modal__retry')
        .exists()
    ).toBe(true)

    await wrapper
      .findComponent(FieldRichTextModal)
      .find('.rich-text-modal__retry')
      .trigger('click')
    await flushPromises()
    expect(wrapper.emitted('update')).toHaveLength(2)
    expect(wrapper.emitted('update')[1][0]).toBe('latest')
    await resolveSave(wrapper, 1)
    expect(wrapper.vm.saveState).toBe('saved')
  })

  test('closing flushes immediately, waits for success, and stays open on failure', async () => {
    const wrapper = await mountComponent()
    await openDocument(wrapper)
    await editContent(wrapper, 'world')

    const closePromise = wrapper.vm.$refs.expandedModal.hide()
    await flushPromises()
    expect(wrapper.emitted('update')).toHaveLength(1)
    expect(wrapper.vm.isModalOpen()).toBe(true)

    wrapper.emitted('update')[0][2].onError()
    await expect(closePromise).resolves.toBe(false)
    expect(wrapper.vm.isModalOpen()).toBe(true)
    expect(wrapper.vm.saveState).toBe('error')

    const retryClosePromise = wrapper.vm.$refs.expandedModal.hide()
    await flushPromises()
    expect(wrapper.emitted('update')).toHaveLength(2)
    await resolveSave(wrapper, 1)
    await expect(retryClosePromise).resolves.toBe(true)
    await vi.runAllTimersAsync()
    expect(wrapper.vm.opened).toBe(false)
  })
})
