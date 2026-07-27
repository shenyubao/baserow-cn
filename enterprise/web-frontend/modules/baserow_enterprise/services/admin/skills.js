export default (client) => {
  return {
    fetchConfigs(page = 1, search = '') {
      const params = { page }
      if (search) {
        params.search = search
      }
      return client.get('/admin/skills/configs/', { params })
    },
    fetchConfig(userId) {
      return client.get(`/admin/skills/configs/${userId}/`)
    },
    updateConfig(userId, { allowlist, denylist }) {
      return client.post(`/admin/skills/configs/${userId}/`, {
        allowlist,
        denylist,
      })
    },
    fetchAvailable() {
      return client.get('/admin/skills/available/')
    },
  }
}
