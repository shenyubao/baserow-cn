import { TestApp } from '@baserow/test/helpers/testApp'

describe('Application store', () => {
  let testApp = null

  beforeEach(() => {
    testApp = new TestApp()
  })

  afterEach(async () => {
    await testApp.afterEach()
  })

  test('can fetch applications using the lightweight response', async () => {
    testApp.mock
      .onGet('applications/', { params: { lightweight: true } })
      .reply(200, [])

    await testApp.store.dispatch('application/fetchAll', { lightweight: true })

    expect(testApp.mock.history.get).toHaveLength(1)
    expect(testApp.mock.history.get[0].params).toStrictEqual({
      lightweight: true,
    })
  })
})
