import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// In development the API runs on :5000; Vite forwards /api to it, so no CORS setup is needed.
export default defineConfig({
  base: '/app/',   // the website is served at / and the app at /app/
  plugins: [react()],
  server: { port: 5173, proxy: { '/api': process.env.API_PROXY || 'http://localhost:5000' } },
})
