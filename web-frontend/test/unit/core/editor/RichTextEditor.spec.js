import RichTextEditor from '@baserow/modules/core/components/editor/RichTextEditor.vue'
import { plainTextToMarkdown } from '@baserow/modules/core/editor/richTextClipboard'
import { richTextSlashCommandsPluginKey } from '@baserow/modules/core/editor/richTextSlashCommands'
import { TestApp } from '@baserow/test/helpers/testApp'
import { flushPromises } from '@vue/test-utils'

describe('RichTextEditor Markdown persistence', () => {
  let testApp

  beforeEach(() => {
    testApp = new TestApp()
  })

  afterEach(async () => {
    await testApp.afterEach()
  })

  const mountEditor = (modelValue, props = {}) =>
    testApp.mount(RichTextEditor, {
      props: {
        modelValue,
        enableRichTextFormatting: true,
        ...props,
      },
      global: {
        stubs: {
          RichTextEditorBubbleMenu: true,
          RichTextEditorFloatingMenu: true,
        },
      },
    })

  test('renders and saves empty lines from Markdown', async () => {
    const wrapper = await mountEditor('A\n\n\n\nB')
    const paragraphs = wrapper.findAll('.tiptap p')

    expect(paragraphs).toHaveLength(3)
    expect(paragraphs.map((paragraph) => paragraph.text())).toStrictEqual([
      'A',
      '',
      'B',
    ])
    expect(wrapper.vm.serializeToMarkdown()).toBe('A\n\n\n\nB')
  })

  test('treats a nullable database value as empty content', async () => {
    const wrapper = await mountEditor(null)

    expect(wrapper.findAll('.tiptap p')).toHaveLength(1)
    expect(wrapper.vm.serializeToMarkdown()).toBe('')
  })

  test('parses Markdown when the model value changes', async () => {
    const wrapper = await mountEditor('plain')

    await wrapper.setProps({ modelValue: '**bold**\nnext' })

    expect(wrapper.find('.tiptap strong').text()).toBe('bold')
    expect(wrapper.find('.tiptap br').exists()).toBe(true)
    expect(wrapper.vm.serializeToMarkdown()).toBe('**bold**  \nnext')
  })

  test('inserts a new paragraph when Enter is pressed', async () => {
    const wrapper = await mountEditor('first')
    const editor = wrapper.find('.tiptap')

    await editor.trigger('keydown', { key: 'Enter', code: 'Enter' })

    expect(wrapper.findAll('.tiptap p')).toHaveLength(2)
  })

  test('emits the document as ProseMirror JSON on update', async () => {
    const wrapper = await mountEditor('first')

    await wrapper.find('.tiptap').trigger('keydown', { key: 'Enter' })

    const emitted = wrapper.emitted('update:modelValue')
    expect(emitted).toBeTruthy()
    expect(emitted.at(-1)[0]).toMatchObject({ type: 'doc' })
  })

  test('preserves repeated blank lines pasted from a quoted grid cell', async () => {
    const wrapper = await mountEditor('')

    await wrapper.find('.tiptap').trigger('paste', {
      clipboardData: {
        getData: (type) => (type === 'text/plain' ? '"ciao\n\n\n\nmiao"' : ''),
      },
    })

    expect(
      wrapper.findAll('.tiptap p').map((paragraph) => paragraph.text())
    ).toStrictEqual(['ciao', '', '', '', 'miao'])
    expect(
      wrapper
        .findAll('.tiptap p')
        .slice(1, 4)
        .every((paragraph) => paragraph.find('br').exists())
    ).toBe(true)
    const reopened = await mountEditor(wrapper.vm.serializeToMarkdown())

    expect(reopened.find('.tiptap').html()).toBe(wrapper.find('.tiptap').html())
  })

  test('preserves repeated blank lines pasted as plain text', async () => {
    const wrapper = await mountEditor('')

    await wrapper.find('.tiptap').trigger('paste', {
      clipboardData: {
        getData: (type) => (type === 'text/plain' ? 'ciao\n\n\n\nmiao' : ''),
      },
    })

    const paragraphs = wrapper.findAll('.tiptap p')
    expect(paragraphs.map((paragraph) => paragraph.text())).toStrictEqual([
      'ciao',
      '',
      '',
      '',
      'miao',
    ])
    expect(
      paragraphs.slice(1, 4).every((paragraph) => paragraph.find('br').exists())
    ).toBe(true)
    const reopened = await mountEditor(wrapper.vm.serializeToMarkdown())

    expect(reopened.find('.tiptap').html()).toBe(wrapper.find('.tiptap').html())
  })

  test('preserves trailing empty paragraphs copied from another rich text editor', async () => {
    const markdown = 'Line1\n\n\n\nLine3\n\n\n\nline5\n\n&nbsp;'
    const source = await mountEditor(markdown)
    const clipboard = {}
    const clipboardData = {
      clearData: () => {
        Object.keys(clipboard).forEach((type) => delete clipboard[type])
      },
      getData: (type) => clipboard[type] ?? '',
      setData: (type, value) => {
        clipboard[type] = value
      },
    }
    const copyEvent = new Event('copy', {
      bubbles: true,
      cancelable: true,
    })
    Object.defineProperty(copyEvent, 'clipboardData', {
      value: clipboardData,
    })

    source.vm.editor.commands.selectAll()
    source.find('.tiptap').element.dispatchEvent(copyEvent)
    expect(clipboard['text/plain']).toBe(markdown)

    const target = await mountEditor('')
    await target.find('.tiptap').trigger('paste', {
      // Some browsers only expose text/plain here. The editor-copy marker must
      // still prevent this Markdown from being inserted as literal plain text.
      clipboardData: {
        getData: (type) =>
          type === 'text/plain' ? clipboard['text/plain'] : '',
      },
    })

    expect(
      target.findAll('.tiptap p').map((paragraph) => paragraph.text())
    ).toStrictEqual(['Line1', '', 'Line3', '', 'line5', ''])
    expect(target.vm.serializeToMarkdown()).toBe(markdown)
  })

  test('renders repeated plain text newlines converted to Markdown', async () => {
    const markdown = plainTextToMarkdown('ciao\n\n\n\nmiao')
    const wrapper = await mountEditor(markdown)

    expect(
      wrapper.findAll('.tiptap p').map((paragraph) => paragraph.text())
    ).toStrictEqual(['ciao', '', '', '', 'miao'])
    const reopened = await mountEditor(wrapper.vm.serializeToMarkdown())

    expect(reopened.find('.tiptap').html()).toBe(wrapper.find('.tiptap').html())
  })

  test('keeps the selection menu hidden after its selection scrolls away', async () => {
    const wrapper = await testApp.mount(RichTextEditor, {
      props: {
        modelValue: 'selected text',
        enableRichTextFormatting: true,
      },
    })
    await new Promise((resolve) => setTimeout(resolve))

    wrapper.vm.$refs.root.getBoundingClientRect = () => ({
      top: 100,
      bottom: 200,
    })
    wrapper.vm.editor.view.coordsAtPos = () => ({
      top: 300,
      bottom: 320,
      left: 100,
      right: 100,
    })
    wrapper.vm.editor.commands.focus()
    wrapper.vm.editor.commands.setTextSelection({ from: 1, to: 9 })
    await new Promise((resolve) => setTimeout(resolve))

    // Force it visible so the assertion proves the scroll handler hid it, not an
    // earlier selection-time visibility update.
    wrapper.vm.$refs.bubbleMenu.$el.style.visibility = 'visible'
    wrapper.vm.$refs.root.dispatchEvent(new Event('scroll'))
    await new Promise((resolve) => setTimeout(resolve))

    expect(wrapper.vm.$refs.bubbleMenu.$el.style.visibility).toBe('hidden')
  })

  test('destroys editor resources when unmounted', async () => {
    const wrapper = await mountEditor('content')
    const destroyEditor = vi.spyOn(wrapper.vm.editor, 'destroy')
    const disconnectResizeObserver = vi.spyOn(
      wrapper.vm.resizeObserver,
      'disconnect'
    )

    wrapper.unmount()

    expect(destroyEditor).toHaveBeenCalledOnce()
    expect(disconnectResizeObserver).toHaveBeenCalledOnce()
  })

  test('keeps one root mousedown handler after recreating the editor', async () => {
    const wrapper = await testApp.mount(RichTextEditor, {
      props: {
        modelValue: 'content',
        enableRichTextFormatting: true,
      },
    })

    await wrapper.setProps({ editable: false })
    await wrapper.setProps({ editable: true })

    const collapse = vi.spyOn(wrapper.vm.$refs.floatingMenu, 'collapse')
    wrapper.vm.$refs.root.dispatchEvent(
      new MouseEvent('mousedown', { bubbles: true })
    )

    expect(collapse).toHaveBeenCalledOnce()
  })
})

describe('RichTextEditor slash commands and images', () => {
  let testApp

  beforeEach(() => {
    testApp = new TestApp()
  })

  afterEach(async () => {
    await testApp.afterEach()
  })

  const mountEditor = (modelValue = '', props = {}) =>
    testApp.mount(RichTextEditor, {
      props: {
        modelValue,
        enableRichTextFormatting: true,
        ...props,
      },
      global: {
        stubs: {
          RichTextEditorBubbleMenu: true,
          RichTextEditorFloatingMenu: true,
        },
      },
    })

  const typeSlashQuery = async (wrapper, query) => {
    wrapper.vm.editor.chain().focus().insertContent(`/${query}`).run()
    await flushPromises()
  }

  const slashMenu = () =>
    document.body.querySelector('.rich-text-editor__slash-command-list')

  test('filters Slash commands by stable aliases and executes with Enter', async () => {
    const wrapper = await mountEditor()

    await typeSlashQuery(wrapper, 'h1')

    expect(slashMenu()).not.toBeNull()
    expect(slashMenu().querySelectorAll('button')).toHaveLength(1)
    expect(slashMenu().textContent).toContain(
      'richTextEditorFloatingMenu.heading1'
    )

    await wrapper.find('.tiptap').trigger('keydown', { key: 'Enter' })
    await flushPromises()

    expect(wrapper.find('.tiptap h1').exists()).toBe(true)
    expect(wrapper.find('.tiptap').text()).not.toContain('/h1')
    expect(slashMenu()).toBeNull()
  })

  test('executes a Slash command by mouse without losing the editor selection', async () => {
    const wrapper = await mountEditor()

    await typeSlashQuery(wrapper, 'blockquote')
    slashMenu()
      .querySelector('button')
      .dispatchEvent(new MouseEvent('click', { bubbles: true }))
    await flushPromises()

    expect(wrapper.find('.tiptap blockquote').exists()).toBe(true)
    expect(wrapper.find('.tiptap').text()).not.toContain('/blockquote')
  })

  test.each([
    ['paragraph', '.tiptap p'],
    ['h2', '.tiptap h2'],
    ['h3', '.tiptap h3'],
    ['unordered', '.tiptap ul'],
    ['numbered', '.tiptap ol'],
    ['todo', '.tiptap ul[data-type="taskList"]'],
    ['divider', '.tiptap hr'],
    ['codeblock', '.tiptap pre'],
  ])('executes the %s block command', async (query, selector) => {
    const wrapper = await mountEditor()

    await typeSlashQuery(wrapper, query)
    slashMenu()
      .querySelector('button')
      .dispatchEvent(new MouseEvent('click', { bubbles: true }))
    await flushPromises()

    expect(wrapper.find(selector).exists()).toBe(true)
    expect(wrapper.find('.tiptap').text()).not.toContain(`/${query}`)
  })

  test('opens the image picker from the Slash command', async () => {
    const wrapper = await mountEditor('', { uploadFile: vi.fn() })
    const input = wrapper.find('input[type="file"]')
    const openPicker = vi.spyOn(input.element, 'click')

    await typeSlashQuery(wrapper, 'image')
    slashMenu()
      .querySelector('button')
      .dispatchEvent(new MouseEvent('click', { bubbles: true }))
    await flushPromises()

    expect(openPicker).toHaveBeenCalledOnce()
    expect(wrapper.find('.tiptap').text()).not.toContain('/image')
  })

  test('supports keyboard navigation, empty results, Escape, and cleanup', async () => {
    const wrapper = await mountEditor('', {
      uploadFile: vi.fn(),
    })

    await typeSlashQuery(wrapper, '')
    expect(slashMenu().querySelectorAll('button')).toHaveLength(11)

    await wrapper.find('.tiptap').trigger('keydown', { key: 'ArrowDown' })
    expect(
      slashMenu()
        .querySelectorAll('button')[1]
        .classList.contains(
          'rich-text-editor__slash-command-list-item--selected'
        )
    ).toBe(true)

    await wrapper.find('.tiptap').trigger('keydown', { key: 'Escape' })
    await flushPromises()
    expect(slashMenu()).toBeNull()

    wrapper.vm.editor.commands.setContent('')
    await typeSlashQuery(wrapper, 'does-not-exist')
    expect(slashMenu().querySelectorAll('button')).toHaveLength(0)
    expect(slashMenu().textContent).toContain(
      'richTextEditorSlashCommands.noResults'
    )

    wrapper.unmount()
    expect(slashMenu()).toBeNull()
  })

  test('uses an independent plugin key alongside mention suggestions', async () => {
    const wrapper = await mountEditor('', {
      mentionableUsers: [{ user_id: 1, name: 'Ada' }],
    })
    const suggestionPlugins = wrapper.vm.editor.state.plugins.filter(
      (plugin) => {
        const state = plugin.getState(wrapper.vm.editor.state)
        return (
          state &&
          Object.prototype.hasOwnProperty.call(state, 'active') &&
          Object.prototype.hasOwnProperty.call(state, 'query') &&
          Object.prototype.hasOwnProperty.call(state, 'dismissedRange')
        )
      }
    )

    expect(suggestionPlugins).toHaveLength(2)
    expect(new Set(suggestionPlugins.map((plugin) => plugin.key)).size).toBe(2)
    expect(
      richTextSlashCommandsPluginKey.getState(wrapper.vm.editor.state)
    ).toBeDefined()
  })

  test.each(['# Heading', '- list item', '```\ncode\n```'])(
    'does not trigger inside non-paragraph blocks',
    async (content) => {
      const wrapper = await mountEditor(content)

      wrapper.vm.editor.commands.focus('end')
      wrapper.vm.editor.commands.insertContent('/')
      await flushPromises()

      expect(slashMenu()).toBeNull()
    }
  )

  test('does not trigger after existing paragraph text', async () => {
    const wrapper = await mountEditor('Before')

    wrapper.vm.editor.commands.focus('end')
    wrapper.vm.editor.commands.insertContent('/')
    await flushPromises()

    expect(slashMenu()).toBeNull()
  })

  test('uploads images sequentially, keeps partial success, and allows repeats', async () => {
    const failedUpload = new Error('upload failed')
    failedUpload.handler = { notifyIf: vi.fn() }
    const uploadFile = vi
      .fn()
      .mockResolvedValueOnce({
        data: {
          url: 'https://files.example/first.png',
          original_name: 'first.png',
        },
      })
      .mockRejectedValueOnce(failedUpload)
      .mockResolvedValueOnce({
        data: {
          url: 'https://files.example/second.gif',
          original_name: 'second.gif',
        },
      })
      .mockResolvedValueOnce({
        data: {
          url: 'https://files.example/first.png',
          original_name: 'first.png',
        },
      })
    const wrapper = await mountEditor('', { uploadFile })
    const first = new File(['first'], 'first.png', { type: 'image/png' })
    const failed = new File(['failed'], 'failed.webp', {
      type: 'image/webp',
    })
    const unsupported = new File(['svg'], 'unsafe.svg', {
      type: 'image/svg+xml',
    })
    const second = new File(['second'], 'second.gif', { type: 'image/gif' })
    const input = wrapper.find('input[type="file"]')
    Object.defineProperty(input.element, 'files', {
      configurable: true,
      value: [first, failed, unsupported, second, first],
    })

    await input.trigger('change')
    await flushPromises()

    expect(uploadFile.mock.calls.map(([file]) => file.name)).toEqual([
      'first.png',
      'failed.webp',
      'second.gif',
      'first.png',
    ])
    const images = wrapper.findAll('.tiptap img')
    expect(images).toHaveLength(3)
    expect(images[0].attributes('alt')).toBe('first')
    expect(images[1].attributes('alt')).toBe('second')
    expect(images[2].attributes('alt')).toBe('first')
    expect(wrapper.vm.serializeToMarkdown()).toBe(
      '![first](https://files.example/first.png)\n\n![second](https://files.example/second.gif)\n\n![first](https://files.example/first.png)'
    )
    expect(failedUpload.handler.notifyIf).toHaveBeenCalledWith('userFile')
    expect(input.element.value).toBe('')
  })

  test('renders stored images read-only without registering uploads', async () => {
    const wrapper = await mountEditor(
      '![Diagram](https://files.example/diagram.png)',
      { editable: false }
    )

    expect(wrapper.find('.tiptap img').attributes('alt')).toBe('Diagram')
    expect(wrapper.find('input[type="file"]').exists()).toBe(false)
    expect(wrapper.vm.serializeToMarkdown()).toBe(
      '![Diagram](https://files.example/diagram.png)'
    )
  })
})

describe('RichTextEditor plain text mode', () => {
  let testApp

  beforeEach(() => {
    testApp = new TestApp()
  })

  afterEach(async () => {
    await testApp.afterEach()
  })

  const mountEditor = (modelValue, props = {}) =>
    testApp.mount(RichTextEditor, {
      props: { modelValue, ...props },
      global: {
        stubs: {
          RichTextEditorBubbleMenu: true,
          RichTextEditorFloatingMenu: true,
        },
      },
    })

  test('does not interpret Markdown syntax', async () => {
    const wrapper = await mountEditor('**bold** and # heading')

    expect(wrapper.find('.tiptap strong').exists()).toBe(false)
    expect(wrapper.find('.tiptap h1').exists()).toBe(false)
    expect(wrapper.find('.tiptap p').text()).toBe('**bold** and # heading')
  })

  test('serializes to plain text with newline separators', async () => {
    const wrapper = await mountEditor('first')
    wrapper.vm.focus()
    await wrapper.find('.tiptap').trigger('keydown', { key: 'Enter' })

    expect(wrapper.vm.serializeToMarkdown()).toBe('first\n')
  })

  test('renders a stored comment document with mentions', async () => {
    const legacyDocument = {
      type: 'doc',
      content: [
        {
          type: 'paragraph',
          content: [
            { type: 'text', text: 'Hello ' },
            { type: 'mention', attrs: { id: '5' } },
            { type: 'text', text: ' and ' },
            { type: 'mention', attrs: { id: '99' } },
            { type: 'hardBreak' },
            { type: 'text', text: 'second line' },
          ],
        },
      ],
    }
    const wrapper = await mountEditor(legacyDocument, {
      editable: false,
      mentionableUsers: [{ user_id: 5, name: 'Jane Doe' }],
    })

    const mentions = wrapper.findAll('.rich-text-editor__mention')
    expect(mentions).toHaveLength(2)
    expect(mentions[0].text()).toBe('@Jane Doe')
    expect(mentions[1].text()).toBe('@99')
    expect(mentions[1].classes()).toContain(
      'rich-text-editor__mention--user-gone'
    )
    expect(wrapper.find('.tiptap').attributes('contenteditable')).toBe('false')
    expect(wrapper.find('.tiptap br').exists()).toBe(true)
  })
})

describe('RichTextEditor enter stops editing', () => {
  let testApp

  beforeEach(() => {
    testApp = new TestApp()
  })

  afterEach(async () => {
    await testApp.afterEach()
  })

  const mountEditor = (modelValue) =>
    testApp.mount(RichTextEditor, {
      props: { modelValue, enterStopEdit: true },
      global: {
        stubs: {
          RichTextEditorBubbleMenu: true,
          RichTextEditorFloatingMenu: true,
        },
      },
    })

  test('emits stop-edit instead of inserting a paragraph', async () => {
    const wrapper = await mountEditor('some comment')

    await wrapper.find('.tiptap').trigger('keydown', { key: 'Enter' })

    expect(wrapper.emitted('stop-edit')).toHaveLength(1)
    expect(wrapper.findAll('.tiptap p')).toHaveLength(1)
  })

  test('does not emit stop-edit while the document is empty', async () => {
    const wrapper = await mountEditor(null)

    await wrapper.find('.tiptap').trigger('keydown', { key: 'Enter' })

    expect(wrapper.emitted('stop-edit')).toBeUndefined()
  })
})
