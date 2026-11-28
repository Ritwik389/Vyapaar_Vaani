import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

// The build goes straight into ../static, which FastAPI serves. Assets live under /static/.
export default defineConfig({
  base: '/static/',
  plugins: [vue()],
  build: { outDir: '../static', emptyOutDir: true },
  server: { port: 5173, proxy: { '/api': 'http://localhost:3000', '/c': 'http://localhost:3000', '/statement': 'http://localhost:3000' } },
  test: { environment: 'node' }
})
