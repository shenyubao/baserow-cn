<template>
  <div class="layout__col-2-scroll layout__col-2-scroll--white-background">
    <div class="admin-view__header">
      <h1>{{ $t('pythonRunnerAdmin.title') }}</h1>
      <p>{{ $t('pythonRunnerAdmin.description') }}</p>
    </div>
    <div class="admin-view__body">
      <h2>{{ $t('pythonRunnerAdmin.registries') }}</h2>
      <form class="margin-bottom-3" @submit.prevent="createRegistry">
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
        <Button type="primary" @click="createRegistry">{{
          $t('pythonRunnerAdmin.addRegistry')
        }}</Button>
      </form>
      <ul class="margin-bottom-3">
        <li v-for="item in registries" :key="item.id">
          {{ item.name }} — {{ item.url }}
        </li>
      </ul>

      <h2>{{ $t('pythonRunnerAdmin.images') }}</h2>
      <form class="margin-bottom-3" @submit.prevent="createImage">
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
        <Button type="primary" @click="createImage">{{
          $t('pythonRunnerAdmin.addImage')
        }}</Button>
      </form>
      <table class="table">
        <tbody>
          <tr v-for="item in images" :key="item.id">
            <td>{{ item.name }}</td>
            <td>{{ item.repository }}:{{ item.tag }}</td>
            <td>{{ item.verification_status }}</td>
            <td>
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
  </div>
</template>

<script>
import service from '@baserow_enterprise/services/admin/pythonRunner'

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
      const api = service(this.$client)
      const [registries, images] = await Promise.all([
        api.listRegistries(),
        api.listImages(),
      ])
      this.registries = registries.data
      this.images = images.data
    },
    async createRegistry() {
      await service(this.$client).createRegistry(this.registry)
      this.registry = { name: '', url: '', username: '', password: '' }
      await this.refresh()
    },
    async createImage() {
      await service(this.$client).createImage(this.image)
      await this.refresh()
    },
    async verifyImage(image) {
      await service(this.$client).verifyImage(image.id)
      await this.refresh()
    },
    async blockImage(image) {
      await service(this.$client).updateImage(image.id, {
        is_emergency_blocked: true,
        is_selectable: false,
      })
      await this.refresh()
    },
  },
}
</script>
