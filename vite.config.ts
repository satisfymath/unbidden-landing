import { resolve } from 'node:path'
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  base: './',
  build: {
    target: 'es2020',
    sourcemap: false,
    // two pages: the landing, and unbidden.cl/mina (the mining product)
    rollupOptions: { input: { main: resolve(import.meta.dirname, 'index.html'), mina: resolve(import.meta.dirname, 'mina/index.html') } },
  },
  server: { host: '0.0.0.0', port: 5173 },
})
