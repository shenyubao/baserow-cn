import {
  CORE_PYTHON_CODE_SERVICE_DEFAULT_CODE,
  CorePythonCodeServiceType,
} from '@baserow_enterprise/integrations/core/serviceTypes'

describe('Core Python code service type', () => {
  test('uses the Python main(context) example by default', () => {
    const type = new CorePythonCodeServiceType({
      app: { $i18n: { t: (value) => value } },
    })

    const values = type.getDefaultValues(null, {})

    expect(values.code).toBe(CORE_PYTHON_CODE_SERVICE_DEFAULT_CODE)
    expect(values.code).toContain('def main(context):')
    expect(values.runtime_image_id).toBeNull()
  })

  test('has an independent persisted type', () => {
    expect(CorePythonCodeServiceType.getType()).toBe('python_code')
  })
})
