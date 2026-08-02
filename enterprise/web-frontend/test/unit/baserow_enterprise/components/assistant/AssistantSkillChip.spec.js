import { mount } from '@vue/test-utils'

import AssistantSkillChip from '@baserow_enterprise/components/assistant/AssistantSkillChip.vue'

describe('AssistantSkillChip', () => {
  it('renders the slash-prefixed name and a remove button when removable', () => {
    const wrapper = mount(AssistantSkillChip, {
      props: { name: 'alpha', description: 'Alpha skill', removable: true },
    })
    expect(wrapper.text()).toContain('/alpha')
    const button = wrapper.find('button.assistant__skill-chip-remove')
    expect(button.exists()).toBe(true)
    expect(button.attributes('aria-label')).toContain('alpha')
  })

  it('does not render a remove button when not removable', () => {
    const wrapper = mount(AssistantSkillChip, {
      props: { name: 'alpha', description: 'Alpha skill' },
    })
    expect(wrapper.find('button.assistant__skill-chip-remove').exists()).toBe(false)
  })

  it('emits remove when the close button is clicked', async () => {
    const wrapper = mount(AssistantSkillChip, {
      props: { name: 'alpha', description: 'Alpha skill', removable: true },
    })
    await wrapper.find('button.assistant__skill-chip-remove').trigger('click')
    expect(wrapper.emitted('remove')[0]).toEqual(['alpha'])
  })
})
