export default (client) => ({
  listRegistries() {
    return client.get('/admin/python-runner/registries/')
  },
  createRegistry(values) {
    return client.post('/admin/python-runner/registries/', values)
  },
  listImages() {
    return client.get('/admin/python-runner/images/')
  },
  createImage(values) {
    return client.post('/admin/python-runner/images/', values)
  },
  updateImage(id, values) {
    return client.patch(`/admin/python-runner/images/${id}/`, values)
  },
  verifyImage(id) {
    return client.post(`/admin/python-runner/images/${id}/verify/`)
  },
})
