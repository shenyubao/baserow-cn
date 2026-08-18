import { TestApp } from '@baserow/test/helpers/testApp'

describe('Automation workflow store', () => {
  let testApp = null

  beforeEach(() => {
    testApp = new TestApp()
  })

  afterEach(async () => {
    await testApp.afterEach()
  })

  test('fetches missing immediate dispatch values for a workspace in parallel', async () => {
    const workspace = { id: 1 }
    const automation = {
      id: 10,
      type: 'automation',
      workspace,
      workflows: [
        { id: 101, name: 'Manual workflow', order: 1 },
        {
          id: 102,
          name: 'Loaded workflow',
          order: 2,
          immediate_dispatch: false,
        },
      ],
    }

    testApp.store.commit('application/SET_ITEMS', [automation])
    testApp.mock.onGet('automation/workflows/101/').reply(200, {
      id: 101,
      automation_id: 10,
      name: 'Manual workflow',
      order: 1,
      immediate_dispatch: true,
    })

    await testApp.store.dispatch(
      'automationWorkflow/fetchImmediateDispatchForWorkspace',
      workspace
    )

    expect(automation.workflows[0].immediate_dispatch).toBe(true)
    expect(automation.workflows[1].immediate_dispatch).toBe(false)
    expect(testApp.mock.history.get).toHaveLength(1)
  })

  test('does not refetch workflows that already have immediate dispatch values', async () => {
    const workspace = { id: 1 }
    const automation = {
      id: 10,
      type: 'automation',
      workspace,
      workflows: [{ id: 101, immediate_dispatch: true }],
    }

    testApp.store.commit('application/SET_ITEMS', [automation])

    await testApp.store.dispatch(
      'automationWorkflow/fetchImmediateDispatchForWorkspace',
      workspace
    )

    expect(testApp.mock.history.get).toHaveLength(0)
  })
})
