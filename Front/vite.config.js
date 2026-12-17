import { defineConfig } from 'vite'

const origin = process.env.API_ORIGIN ?? 'http://127.0.0.1:8000'

export default defineConfig({
  server: {
    proxy: { '/api': origin, '/vms/': origin },
  },
})
