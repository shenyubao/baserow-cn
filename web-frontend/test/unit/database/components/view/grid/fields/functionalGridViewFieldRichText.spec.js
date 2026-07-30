import { TestApp } from '@baserow/test/helpers/testApp'
import FunctionalGridViewFieldRichText from '@baserow/modules/database/components/view/grid/fields/FunctionalGridViewFieldRichText'
import { defineComponent } from 'vue'

describe('FunctionalGridViewFieldRichText document block', () => {
  let testApp

  beforeEach(() => {
    testApp = new TestApp()
  })

  afterEach(async () => {
    await testApp.afterEach()
  })

  const field = {
    id: 1,
    type: 'long_text',
    long_text_enable_rich_text: true,
  }

  const mountComponent = (value) =>
    testApp.mount(FunctionalGridViewFieldRichText, {
      props: { field, value },
    })

  test.each([
    ['# Title\n\nBody', 'Title'],
    ['- **Bold item**', 'Bold item'],
    ['> A [link](https://baserow.io)', 'A link'],
    ['![Photo alt](https://example.com/photo.png)', 'Photo alt'],
  ])('derives a plain document title from Markdown', async (value, title) => {
    const wrapper = await mountComponent(value)

    expect(wrapper.find('.grid-field-rich-text__document-title').text()).toBe(
      title
    )
    expect(wrapper.find('h1').exists()).toBe(false)
    expect(wrapper.find('img').exists()).toBe(false)
  })

  test('shows the empty and untitled document labels', async () => {
    const empty = await mountComponent('')
    const imageWithoutAlt = await mountComponent(
      '![](https://example.com/photo.png)'
    )

    expect(empty.find('.grid-field-rich-text__document-title').text()).toBe(
      'richTextDocument.empty'
    )
    expect(
      imageWithoutAlt.find('.grid-field-rich-text__document-title').text()
    ).toBe('richTextDocument.untitled')
  })

  test('limits the title to 60 characters', async () => {
    const wrapper = await mountComponent('x'.repeat(100))
    const title = wrapper.find('.grid-field-rich-text__document-title').text()

    expect(title).toHaveLength(60)
    expect(title.endsWith('…')).toBe(true)
  })

  test('selects an unselected cell and opens the real editor with one click', async () => {
    const openDocument = vi.fn()
    const SelectedField = defineComponent({
      template: '<div class="selected-field"></div>',
      methods: { openDocument },
    })
    const Parent = defineComponent({
      components: { FunctionalGridViewFieldRichText, SelectedField },
      data: () => ({ selected: false }),
      methods: {
        selectCell() {
          this.selected = true
        },
      },
      template: `
        <FunctionalGridViewFieldRichText
          v-if="!selected"
          :field="field"
          value="Document"
        />
        <SelectedField v-else ref="selectedField" />
      `,
      setup: () => ({ field }),
    })
    const wrapper = await testApp.mount(Parent)

    await wrapper.find('.grid-field-rich-text__document').trigger('click')
    await wrapper.vm.$nextTick()

    expect(wrapper.find('.selected-field').exists()).toBe(true)
    expect(openDocument).toHaveBeenCalledOnce()
  })
})
