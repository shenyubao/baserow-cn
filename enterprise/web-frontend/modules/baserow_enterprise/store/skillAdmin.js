import skillsAdmin from '@baserow_enterprise/services/admin/skills'
import { notifyIf } from '@baserow/modules/core/utils/error'

export const state = () => ({
  configs: [],
  availableSkills: [],
  count: 0,
  loading: false,
})

export const mutations = {
  SET_CONFIGS(state, { results, count }) {
    state.configs = results
    state.count = count
  },
  SET_AVAILABLE(state, skills) {
    state.availableSkills = skills
  },
  SET_LOADING(state, value) {
    state.loading = value
  },
  UPDATE_CONFIG(state, config) {
    const index = state.configs.findIndex((c) => c.user_id === config.user_id)
    if (index !== -1) {
      state.configs.splice(index, 1, config)
    } else {
      state.configs.push(config)
    }
  },
}

export const actions = {
  async fetchAvailable({ commit }) {
    const { $client } = this
    try {
      const { data } = await skillsAdmin($client).fetchAvailable()
      commit('SET_AVAILABLE', data)
    } catch (error) {
      notifyIf(error, 'skills')
    }
  },
  async fetchConfigs({ commit }, { page = 1, search = '' } = {}) {
    const { $client } = this
    commit('SET_LOADING', true)
    try {
      const { data } = await skillsAdmin($client).fetchConfigs(page, search)
      commit('SET_CONFIGS', {
        results: data.results || data,
        count: data.count || (data.results || data).length,
      })
    } catch (error) {
      notifyIf(error, 'skills')
    } finally {
      commit('SET_LOADING', false)
    }
  },
  async updateConfig({ commit }, { userId, allowlist, denylist }) {
    const { $client } = this
    const { data } = await skillsAdmin($client).updateConfig(userId, {
      allowlist,
      denylist,
    })
    commit('UPDATE_CONFIG', data)
    return data
  },
}

export const getters = {
  getConfigs: (state) => state.configs,
  getAvailableSkills: (state) => state.availableSkills,
  getCount: (state) => state.count,
  isLoading: (state) => state.loading,
}

export default {
  namespaced: true,
  state,
  getters,
  actions,
  mutations,
}
