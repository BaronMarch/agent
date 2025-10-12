import { test, expect } from '@playwright/test'

test.describe('Smoke', () => {
  test('loads home and navigates to login', async ({ page }) => {
    await page.goto('/')

    // Ensure login button is visible then navigate
    await expect(page.getByRole('button', { name: /登录|Login/i })).toBeVisible()
    await page.getByRole('button', { name: /登录|Login/i }).click()
    await expect(page).toHaveURL(/\/login/i)
  })
})
