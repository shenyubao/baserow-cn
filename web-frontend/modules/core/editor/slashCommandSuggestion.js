import { VueRenderer } from '@tiptap/vue-3'

import RichTextEditorSlashCommandList from '@baserow/modules/core/components/editor/RichTextEditorSlashCommandList'

export default ({ onOpenChange = () => {} } = {}) => ({
  render: () => {
    let component = null
    let unmount = null

    return {
      onStart(props) {
        component = new VueRenderer(RichTextEditorSlashCommandList, {
          editor: props.editor,
          props,
        })
        unmount = props.mount(component.element)
        onOpenChange(true, component.element)
      },

      onUpdate(props) {
        component?.updateProps(props)
      },

      onKeyDown(props) {
        if (props.event.key === 'Escape') {
          return false
        }
        return component?.ref?.onKeyDown(props) ?? false
      },

      onExit() {
        onOpenChange(false, null)
        unmount?.()
        component?.destroy()
        unmount = null
        component = null
      },
    }
  },
})
