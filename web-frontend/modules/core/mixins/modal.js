/**
 * This mixin is for components that have the Modal component as root element.
 * It will make it easier to call the root modal specific functions.
 */
export default {
  methods: {
    getRootModal() {
      // Search in the refs
      if (this.$refs.modal) {
        return this.$refs.modal
      }

      return null
    },
    getTeleportedElement() {
      const modal = this.getRootModal()
      return modal ? modal.getTeleportedElement() : null
    },
    toggle(...args) {
      const modal = this.getRootModal()
      return modal ? modal.toggle(...args) : false
    },
    show(...args) {
      const modal = this.getRootModal()
      return modal ? modal.show(...args) : false
    },
    hide(...args) {
      const modal = this.getRootModal()
      return modal ? modal.hide(...args) : false
    },
  },
}
