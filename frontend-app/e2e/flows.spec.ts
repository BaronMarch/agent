import { test, expect, Page } from '@playwright/test'

async function setupApiMocks(page: Page) {
  const products = [
    {
      id: 1,
      name_zh: '测试产品一',
      name_en: 'Test Product 1',
      slug: 'p1',
      description_zh: '描述一',
      description_en: 'Description 1',
      specifications_zh: '规格一',
      specifications_en: 'Specs 1',
      main_image: null,
      main_image_data: null,
      gallery_images: [],
      price: 99,
      is_featured: true,
      is_active: true,
      order: 1,
      category: 1,
      category_name: '分类一',
      created_at: '',
      updated_at: ''
    },
    {
      id: 2,
      name_zh: '测试产品二',
      name_en: 'Test Product 2',
      slug: 'p2',
      description_zh: '描述二',
      description_en: 'Description 2',
      specifications_zh: '规格二',
      specifications_en: 'Specs 2',
      main_image: null,
      main_image_data: null,
      gallery_images: [],
      price: 199,
      is_featured: false,
      is_active: true,
      order: 2,
      category: 1,
      category_name: '分类一',
      created_at: '',
      updated_at: ''
    }
  ]

  const categories = [
    {
      id: 1,
      name_zh: '分类一',
      name_en: 'Category 1',
      slug: 'c1',
      description_zh: '分类描述',
      description_en: 'Category desc',
      order: 1,
      is_active: true,
      parent: null,
      children: []
    }
  ]

  const productDetail = {
    ...products[0]
  }

  const contactInfo = [
    { id: 1, contact_type: 'email', value_zh: 'sales@example.com', value_en: 'sales@example.com' },
    { id: 2, contact_type: 'phone', value_zh: '123456789', value_en: '123456789' },
    { id: 3, contact_type: 'address', value_zh: '中国', value_en: 'China' }
  ]

  await page.route('**/api/**', async (route) => {
    const url = route.request().url()
    if (url.endsWith('/api/products/')) {
      return route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify(products) })
    }
    if (/\/api\/products\/p1\/?$/.test(url)) {
      return route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify(productDetail) })
    }
    if (url.endsWith('/api/product-categories/') || url.endsWith('/api/product-categories/tree/')) {
      return route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify(categories) })
    }
    if (url.endsWith('/api/contact-info/')) {
      return route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify(contactInfo) })
    }
    if (url.includes('/api/messages/')) {
      return route.fulfill({ status: 201, contentType: 'application/json', body: JSON.stringify({ id: 1 }) })
    }
    // default fallback to empty
    return route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify([]) })
  })
}

// Critical user flow: browse products -> product detail -> add to cart -> go to contact -> verify cart content imported
// Keeps backend fully mocked via route interceptions.

test.describe('Critical user flows', () => {
  test('browse → detail → add to cart → contact (imports cart message)', async ({ page }) => {
    await setupApiMocks(page)

    // Open products page directly for stability
    await page.goto('/products')

    // Expect mocked products rendered
    await expect(page.getByText('测试产品一')).toBeVisible()

    // Navigate to product detail by clicking product name/card
    await page.getByText('测试产品一').first().click()
    await expect(page).toHaveURL(/\/products\/p1/i)

    // Add to cart
    await page.getByRole('button', { name: /加入采购清单|Add to Cart/i }).click()

    // Cart panel opens
    await expect(page.locator('.cart-panel.open')).toBeVisible()

    // Go to contact page via cart panel action (leave message)
    await page.locator('.cart-panel.open').getByRole('button', { name: /留言询价|Message/i }).click()
    await expect(page).toHaveURL(/\/contact/i)

    // Contact page shows cart indicator and prefilled message content
    await expect(page.getByText(/包含采购清单/)).toBeVisible()
    await expect(page.locator('textarea')).toHaveValue(/产品清单|Product List/)
  })
})
