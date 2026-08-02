export const builtInSlashCommands = [
  {
    id: 'assistant.clear',
    name: '/clear',
    description: 'Start a fresh chat.',
    icon: 'iconoir-broom',
    keywords: ['clear', 'reset', 'history'],
    action: 'clear',
  },
  {
    id: 'assistant.new',
    name: '/new',
    description: 'Open a new empty chat.',
    icon: 'iconoir-plus',
    keywords: ['new', 'start', 'fresh'],
    action: 'new',
  },
  {
    id: 'assistant.login',
    name: '/login',
    description: 'Log in via DingTalk.',
    icon: 'iconoir-login',
    keywords: ['login', 'dingtalk', 'auth'],
    action: 'login',
  },
]
