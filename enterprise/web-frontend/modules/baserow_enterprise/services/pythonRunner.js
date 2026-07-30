export default (client) => ({
  fetchRuntimeImages(workspaceId) {
    return client.get('/python-runtime-images/', {
      params: { workspace_id: workspaceId },
    })
  },
})
