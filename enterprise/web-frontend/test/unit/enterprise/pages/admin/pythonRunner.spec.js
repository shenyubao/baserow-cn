import { flushPromises } from '@vue/test-utils'
import { defineComponent } from 'vue'
import { mountSuspended } from '@nuxt/test-utils/runtime'

import PythonRunnerAdmin from '@baserow_enterprise/pages/admin/pythonRunner'
import pythonRunnerService from '@baserow_enterprise/services/admin/pythonRunner'

vi.mock('@baserow_enterprise/services/admin/pythonRunner', () => ({
  default: vi.fn(),
}))

const FormInputStub = defineComponent({
  name: 'FormInput',
  props: {
    modelValue: {
      type: String,
      default: '',
    },
    placeholder: {
      type: String,
      default: '',
    },
  },
  emits: ['update:modelValue'],
  template:
    '<input :value="modelValue" :placeholder="placeholder" @input="$emit(\'update:modelValue\', $event.target.value)" />',
})

const ButtonStub = defineComponent({
  name: 'Button',
  template: '<button><slot /></button>',
})

async function mountPage(api) {
  pythonRunnerService.mockReturnValue(api)
  const wrapper = await mountSuspended(PythonRunnerAdmin, {
    global: {
      mocks: {
        $client: {},
        $t: (key) => key,
      },
      stubs: {
        FormInput: FormInputStub,
        Button: ButtonStub,
        Dropdown: true,
        DropdownItem: true,
      },
    },
  })
  await flushPromises()
  return wrapper
}

describe('Python runner admin page', () => {
  afterEach(() => {
    vi.clearAllMocks()
  })

  test('shows the registry URL validation error and preserves the form', async () => {
    const validationMessage = {
      title: 'pythonRunnerAdmin.invalidRegistryUrlTitle',
      message: 'pythonRunnerAdmin.invalidRegistryUrlMessage',
    }
    const handler = {
      getMessage: vi.fn().mockReturnValue(validationMessage),
      notifyIf: vi.fn(),
    }
    const api = {
      listRegistries: vi.fn().mockResolvedValue({ data: [] }),
      listImages: vi.fn().mockResolvedValue({ data: [] }),
      createRegistry: vi
        .fn()
        .mockRejectedValue(
          Object.assign(new Error('invalid URL'), { handler })
        ),
    }
    const wrapper = await mountPage(api)
    const registryForm = wrapper.findAll('form')[0]
    const registryUrl = wrapper.find(
      'input[placeholder="pythonRunnerAdmin.registryUrl"]'
    )

    await registryUrl.setValue('dd')
    await registryForm.trigger('submit')
    await flushPromises()

    expect(api.createRegistry).toHaveBeenCalledOnce()
    expect(api.createRegistry).toHaveBeenCalledWith(
      expect.objectContaining({ url: 'dd' })
    )
    expect(handler.getMessage).toHaveBeenCalledWith(
      null,
      null,
      expect.objectContaining({
        url: expect.objectContaining({
          invalid: expect.objectContaining({
            title: 'pythonRunnerAdmin.invalidRegistryUrlTitle',
            message: 'pythonRunnerAdmin.invalidRegistryUrlMessage',
          }),
        }),
      })
    )
    expect(handler.notifyIf).toHaveBeenCalledWith(null, validationMessage)
    expect(registryUrl.element.value).toBe('dd')
    expect(api.listRegistries).toHaveBeenCalledOnce()
  })
})
