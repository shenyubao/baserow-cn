import baseService from '@baserow/modules/core/crudTable/baseService'

export default (client) => {
  return Object.assign(baseService(client, '/admin/workspaces/'), {
    fetchOptions(page, search) {
      const params = { page, size: 20 }
      if (search) {
        params.search = search
      }
      return client.get('/admin/workspaces/options/', { params })
    },
    delete(workspaceId) {
      return client.delete(`/admin/workspaces/${workspaceId}/`)
    },
  })
}
