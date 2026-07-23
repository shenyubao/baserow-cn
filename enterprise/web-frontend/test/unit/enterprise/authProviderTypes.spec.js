import { beforeEach, describe, expect, test } from 'vitest'

import { DingTalkAuthProviderType } from '@baserow_enterprise/authProviderTypes'

describe('DingTalkAuthProviderType', () => {
  let providerType

  beforeEach(() => {
    providerType = new DingTalkAuthProviderType({
      app: {
        $store: {
          getters: {
            'authProviderAdmin/getNextProviderId': 42,
          },
        },
      },
    })
  })

  test('exposes DingTalk OAuth provider metadata', () => {
    expect(providerType.getType()).toBe('dingtalk')
    expect(providerType.getName()).toBe('DingTalk')
    expect(providerType.getProviderName({})).toBe('DingTalk')
    expect(providerType.getProviderName({ name: 'Company DingTalk' })).toBe(
      'Company DingTalk'
    )
    expect(providerType.getIcon()).toBeTruthy()
    expect(providerType.getLoginButtonComponent()).not.toBeNull()
    expect(providerType.getAdminSettingsFormComponent()).not.toBeNull()
  })

  test('builds callback URLs for new and existing providers', () => {
    expect(providerType.getCallbackUrl({})).toBe(
      'http://localhost:3000/api/sso/oauth2/callback/42/'
    )
    expect(providerType.getCallbackUrl({ id: 99 })).toBe(
      'http://localhost:3000/api/sso/oauth2/callback/99/'
    )
  })
})
