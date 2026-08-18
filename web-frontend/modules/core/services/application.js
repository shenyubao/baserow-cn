export default (client) => {
  return {
    fetchAll(workspaceId = null, { lightweight = false } = {}) {
      const workspaceUrl =
        workspaceId !== null ? `workspace/${workspaceId}/` : ''
      const url = `/applications/${workspaceUrl}`
      return lightweight
        ? client.get(url, { params: { lightweight: true } })
        : client.get(url)
    },
    create(workspaceId, values) {
      return client.post(`/applications/workspace/${workspaceId}/`, values)
    },
    asyncDuplicate(applicationId) {
      return client.post(`/applications/${applicationId}/duplicate/async/`)
    },
    get(applicationId) {
      return client.get(`/applications/${applicationId}/`)
    },
    update(applicationId, values) {
      return client.patch(`/applications/${applicationId}/`, values)
    },
    order(workspaceId, order) {
      return client.post(`/applications/workspace/${workspaceId}/order/`, {
        application_ids: order,
      })
    },
    delete(applicationId) {
      return client.delete(`/applications/${applicationId}/`)
    },
  }
}
