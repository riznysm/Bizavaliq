import { defineConfig } from '@playwright/test'

export default defineConfig({
  testDir: './e2e',
  workers: 1,
  use: {
    baseURL: process.env.BIZAVALIQ_TEST_URL ?? 'http://127.0.0.1:8000',
    launchOptions: {
      executablePath: process.env.BIZAVALIQ_CHROMIUM_PATH,
    },
  },
})
