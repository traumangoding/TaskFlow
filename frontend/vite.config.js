import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// Saat pengembangan, /api diteruskan ke backend FastAPI (uvicorn di port 8000),
// jadi peramban tidak perlu CORS. Untuk build produksi, atur VITE_API_URL.
export default defineConfig({
  plugins: [react()],
  server: {
    proxy: {
      '/api': {
        target: process.env.BACKEND_URL || 'http://localhost:8000',
        changeOrigin: true,
        rewrite: (p) => p.replace(/^\/api/, ''),
      },
    },
  },
  test: { environment: 'node' },
})
