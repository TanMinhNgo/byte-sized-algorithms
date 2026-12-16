/// <reference types="vitest/config" />
import tailwindcss from '@tailwindcss/vite'
import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

export default defineConfig({
  plugins: [react(), tailwindcss()],
  // Khi dev, Vite chạy ở 5173 và chuyển /api sang backend FastAPI.
  server: { proxy: { '/api': 'http://localhost:8765' } },
  test: { environment: 'node' },
})
