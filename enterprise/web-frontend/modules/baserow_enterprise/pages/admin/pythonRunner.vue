<template>
  <div class="layout__col-2-scroll layout__col-2-scroll--white-background">
    <main class="python-runner-admin">
      <header class="python-runner-admin__header">
        <h1 class="python-runner-admin__title">
          {{ $t('pythonRunnerAdmin.title') }}
        </h1>
        <p class="python-runner-admin__description">
          {{ $t('pythonRunnerAdmin.description') }}
        </p>
      </header>

      <section class="python-runner-admin__section">
        <h2 class="python-runner-admin__section-title">
          {{ $t('pythonRunnerAdmin.registries') }}
        </h2>
        <form
          class="python-runner-admin__form"
          @submit.prevent="createRegistry"
        >
          <div class="python-runner-admin__form-grid">
            <FormInput
              v-model="registry.name"
              :placeholder="$t('pythonRunnerAdmin.name')"
            />
            <FormInput
              v-model="registry.url"
              :placeholder="$t('pythonRunnerAdmin.registryUrl')"
            />
            <FormInput
              v-model="registry.username"
              :placeholder="$t('pythonRunnerAdmin.username')"
            />
            <FormInput
              v-model="registry.password"
              type="password"
              :placeholder="$t('pythonRunnerAdmin.password')"
            />
          </div>
          <Button type="primary">
            {{ $t('pythonRunnerAdmin.addRegistry') }}
          </Button>
        </form>
        <ul
          v-if="registries.length > 0"
          class="python-runner-admin__registry-list"
        >
          <li
            v-for="item in registries"
            :key="item.id"
            class="python-runner-admin__registry"
          >
            <strong>{{ item.name }}</strong>
            <span>{{ item.url }}</span>
          </li>
        </ul>
      </section>

      <section class="python-runner-admin__section">
        <h2 class="python-runner-admin__section-title">
          {{ $t('pythonRunnerAdmin.images') }}
        </h2>
        <form class="python-runner-admin__form" @submit.prevent="createImage">
          <div class="python-runner-admin__form-grid">
            <FormInput
              v-model="image.name"
              :placeholder="$t('pythonRunnerAdmin.name')"
            />
            <FormInput
              v-model="image.repository"
              :placeholder="$t('pythonRunnerAdmin.repository')"
            />
            <FormInput
              v-model="image.tag"
              :placeholder="$t('pythonRunnerAdmin.tag')"
            />
            <Dropdown v-model="image.registry">
              <DropdownItem
                :value="null"
                :name="$t('pythonRunnerAdmin.publicRegistry')"
              />
              <DropdownItem
                v-for="item in registries"
                :key="item.id"
                :value="item.id"
                :name="item.name"
              />
            </Dropdown>
          </div>
          <Button type="primary">
            {{ $t('pythonRunnerAdmin.addImage') }}
          </Button>
        </form>
        <div class="python-runner-admin__table-wrapper">
          <table class="python-runner-admin__table">
            <tbody>
              <tr v-for="item in images" :key="item.id">
                <td>
                  <strong>{{ item.name }}</strong>
                </td>
                <td class="python-runner-admin__repository">
                  {{ item.repository }}:{{ item.tag }}
                </td>
                <td>
                  <span
                    class="python-runner-admin__status"
                    :class="{
                      'python-runner-admin__status--verified':
                        item.verification_status === 'verified',
                    }"
                  >
                    {{ item.verification_status }}
                  </span>
                </td>
                <td class="python-runner-admin__actions">
                  <Button
                    v-if="item.verification_status !== 'verified'"
                    size="small"
                    @click="verifyImage(item)"
                  >
                    {{ $t('pythonRunnerAdmin.verify') }}
                  </Button>
                  <Button size="small" type="danger" @click="blockImage(item)">
                    {{ $t('pythonRunnerAdmin.emergencyBlock') }}
                  </Button>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </section>
    </main>
  </div>
</template>

<script>
import service from '@baserow_enterprise/services/admin/pythonRunner'
import { ResponseErrorMessage } from '@baserow/modules/core/plugins/clientHandler'
import { notifyIf } from '@baserow/modules/core/utils/error'

export default {
  layout: 'app',
  middleware: 'staff',
  data() {
    return {
      registries: [],
      images: [],
      registry: { name: '', url: '', username: '', password: '' },
      image: {
        name: '',
        repository: '',
        tag: '',
        registry: null,
        python_executable: '/usr/local/bin/python',
      },
    }
  },
  async mounted() {
    await this.refresh()
  },
  methods: {
    async refresh() {
      try {
        const api = service(this.$client)
        const [registries, images] = await Promise.all([
          api.listRegistries(),
          api.listImages(),
        ])
        this.registries = registries.data
        this.images = images.data
      } catch (error) {
        notifyIf(error)
      }
    },
    async createRegistry() {
      try {
        await service(this.$client).createRegistry(this.registry)
        this.registry = { name: '', url: '', username: '', password: '' }
        await this.refresh()
      } catch (error) {
        if (!error.handler) {
          throw error
        }
        const message = error.handler.getMessage(null, null, {
          url: {
            invalid: new ResponseErrorMessage(
              this.$t('pythonRunnerAdmin.invalidRegistryUrlTitle'),
              this.$t('pythonRunnerAdmin.invalidRegistryUrlMessage')
            ),
          },
        })
        error.handler.notifyIf(null, message)
      }
    },
    async createImage() {
      try {
        await service(this.$client).createImage(this.image)
        await this.refresh()
      } catch (error) {
        notifyIf(error)
      }
    },
    async verifyImage(image) {
      try {
        await service(this.$client).verifyImage(image.id)
        await this.refresh()
      } catch (error) {
        notifyIf(error)
      }
    },
    async blockImage(image) {
      try {
        await service(this.$client).updateImage(image.id, {
          is_emergency_blocked: true,
          is_selectable: false,
        })
        await this.refresh()
      } catch (error) {
        notifyIf(error)
      }
    },
  },
}
</script>
