import express from 'express'
import { createProxyMiddleware } from 'http-proxy-middleware'
import { fileURLToPath } from 'node:url'

const app = express()
const directory = fileURLToPath(new URL('./dist/', import.meta.url))
const api = createProxyMiddleware({
  target: process.env.API_ORIGIN ?? 'http://127.0.0.1:8000',
  pathFilter: (path) => path === '/api' || path.startsWith('/api/') || path.startsWith('/vms/'),
})
app.disable('x-powered-by')
app.use(api)
app.use(express.static(directory))
app.get('/', (_, response) => response.sendFile('index.html', { root: directory }))
app.listen(Number(process.env.PORT ?? 3000), process.env.HOST ?? '127.0.0.1')
