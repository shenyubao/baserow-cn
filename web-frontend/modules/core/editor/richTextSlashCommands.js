import { Extension } from '@tiptap/core'
import { PluginKey } from '@tiptap/pm/state'
import Suggestion from '@tiptap/suggestion'

export const richTextSlashCommandsPluginKey = new PluginKey(
  'richTextSlashCommands'
)

const SlashCommands = Extension.create({
  name: 'richTextSlashCommands',

  addOptions() {
    return {
      items: () => [],
      render: () => ({}),
      container: undefined,
    }
  },

  addProseMirrorPlugins() {
    return [
      Suggestion({
        editor: this.editor,
        pluginKey: richTextSlashCommandsPluginKey,
        char: '/',
        startOfLine: true,
        allowedPrefixes: null,
        decorationClass: 'rich-text-editor__slash-command-trigger',
        placement: 'bottom-start',
        offset: { mainAxis: 6 },
        container: this.options.container,
        items: this.options.items,
        render: this.options.render,
        allow: ({ state, range }) => {
          const { selection } = state
          return (
            selection.empty &&
            selection.$from.depth === 1 &&
            selection.$from.parent.type.name === 'paragraph' &&
            range.from === selection.$from.start()
          )
        },
        command: ({ editor, range, props }) => {
          props.command({ editor, range })
        },
      }),
    ]
  },
})

export const createSlashCommands = (options) => SlashCommands.configure(options)
