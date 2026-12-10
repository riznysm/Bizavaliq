import { randomUUID } from 'node:crypto'
import { readFile } from 'node:fs/promises'
import path from 'node:path'

import AxeBuilder from '@axe-core/playwright'
import { expect, test, type Page } from '@playwright/test'

const screenshotDir = process.env.BIZAVALIQ_SCREENSHOT_DIR
const wcagTags = ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa']

async function checkAccessibility(page: Page) {
  const { violations } = await new AxeBuilder({ page }).withTags(wcagTags).analyze()
  expect(violations.map(({ id, nodes }) => ({ id, targets: nodes.map(node => node.target) })))
    .toEqual([])
}

async function screenshot(page: Page, name: string) {
  if (screenshotDir) {
    await page.screenshot({ path: path.join(screenshotDir, name), animations: 'disabled' })
  }
}

test('signed-out pages reflow and pass automated accessibility checks', async ({ page }) => {
  for (const width of [1440, 768, 360, 320]) {
    await page.setViewportSize({ width, height: 900 })
    await page.goto('/')
    await expect(page.getByRole('heading', { name: 'Sign in' })).toBeVisible()
    await expect.poll(() => page.evaluate(() => document.documentElement.scrollWidth)).toBe(width)
  }
  await checkAccessibility(page)
  await screenshot(page, 'mobile-sign-in.png')
})

test('imports synthetic data, exports, forecasts, answers locally and signs out', async ({ page }) => {
  const email = `visitor-${randomUUID()}@example.com`
  const password = randomUUID()
  const errors: string[] = []
  page.on('pageerror', error => errors.push(error.message))

  await page.setViewportSize({ width: 1440, height: 1000 })
  await page.goto('/')
  await page.getByRole('button', { name: 'Create an account' }).click()
  await page.getByLabel('Full name').fill('Demo Analyst')
  await page.getByLabel('Email address').fill(email)
  await page.locator('#auth-password').fill(password)
  await page.getByLabel('Confirm password').fill(password)
  await page.getByRole('button', { name: 'Create account', exact: true }).click()
  await expect(page.getByRole('heading', { name: 'Sign in' })).toBeVisible()
  await page.getByLabel('Email address').fill(email)
  await page.locator('#auth-password').fill(password)
  await page.getByRole('button', { name: 'Sign in', exact: true }).click()
  await expect(page.getByRole('heading', { name: 'No datasets yet' })).toBeVisible()

  await page.getByRole('navigation').getByRole('button', { name: 'Datasets' }).click()
  await page.getByRole('button', { name: 'Use sample CSV' }).click()
  await expect(page.getByLabel('Dataset name')).toHaveValue('sample sales')
  await page.getByLabel('Dataset name').fill('Sample retail sales')
  await page.getByRole('button', { name: 'Import dataset', exact: true }).click()
  await expect(page.getByRole('heading', { name: 'Product performance' })).toBeVisible()

  await page.evaluate(() => window.scrollTo(0, 0))
  await screenshot(page, 'business-overview.png')
  await checkAccessibility(page)

  const [download] = await Promise.all([
    page.waitForEvent('download'),
    page.getByRole('button', { name: 'Download CSV' }).click(),
  ])
  expect(download.suggestedFilename()).toMatch(/^bizavaliq-dataset-\d+\.csv$/)
  const downloadPath = await download.path()
  expect(await readFile(downloadPath, 'utf-8')).toContain('Product,Revenue (LKR),Expenses (LKR)')

  await page.evaluate(() => {
    document.body.dataset.printInvoked = 'false'
    window.print = () => { document.body.dataset.printInvoked = 'true' }
  })
  await page.getByRole('button', { name: 'Print / Save PDF' }).click()
  expect(await page.locator('body').getAttribute('data-print-invoked')).toBe('true')
  const pdf = await page.pdf({ format: 'A4' })
  expect(pdf.subarray(0, 5).toString()).toBe('%PDF-')

  await page.getByRole('button', { name: 'Dark mode' }).click()
  await expect(page.locator('[data-theme="dark"]')).toBeVisible()
  await page.getByRole('button', { name: 'Try sample data' }).click()
  await expect(page.getByRole('heading', { name: 'Revenue forecast' })).toBeVisible()
  await expect(page.getByRole('table', { name: 'Expected monthly revenue' })).toBeVisible()
  await expect(page.getByText(/Sample business data · 36 months analysed/)).toBeVisible()
  await page.getByRole('heading', { name: 'Revenue forecast' }).evaluate(element => {
    const top = element.getBoundingClientRect().top + window.scrollY
    window.scrollTo(0, top - 32)
  })
  await screenshot(page, 'revenue-forecast-dark.png')

  await page.getByRole('button', { name: 'Why is cash flow important?' }).click()
  await expect(page.getByText(/Educational guidance only/)).toBeVisible()
  await checkAccessibility(page)

  for (const width of [768, 360, 320]) {
    await page.setViewportSize({ width, height: 900 })
    await expect.poll(() => page.evaluate(() => document.documentElement.scrollWidth)).toBe(width)
  }

  await page.reload()
  await expect(page.getByRole('heading', { name: 'Business overview' })).toBeVisible()
  await expect(page.locator('[data-theme="dark"]')).toBeVisible()
  await page.locator('.account-menu summary').click()
  await page.getByRole('button', { name: 'Sign out' }).click()
  await expect(page.getByRole('heading', { name: 'Sign in' })).toBeVisible()
  expect((await page.request.get('/api/auth/me')).status()).toBe(401)
  expect(errors).toEqual([])
})
