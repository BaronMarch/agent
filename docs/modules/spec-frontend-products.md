# Frontend Spec: 产品列表页（Products.vue）

基于 `frontend-app/src/views/Products.vue` 与 `src/services/products.ts`。

## 路由（Route）
- path: `/products`
- name: `Products`

## 页面结构与组件（Components）
- 顶部标题与描述：`t('products.title')`、`t('products.description')`
- 工具栏（view-toolbar）
  - 视图切换按钮：分类视图（category）/所有产品（all）
  - 分类选择器：`HierarchicalCategorySelect`（v-model `selectedCategory`，`@category-selected`）
  - 搜索框：`el-input`（`searchQuery`，`debouncedSearch`）
  - 特色产品过滤：`showFeaturedOnly`
  - 重置按钮：`resetFilters()`
- 统计栏（product-stats）
  - 当前产品数、分类筛选名、搜索关键词、当前视图
- 分类视图（category）：
  - 分组 `groupedProductsByCategory`，展开/折叠 `expandedCategories[category.id]`
  - 产品卡片：`<ProductCard :product=... @view-details="viewProductDetails" />`
- 所有产品视图（all）
  - `filteredProducts` 网格
- 空状态：当 `filteredProducts.length===0` 显示 `el-empty`

## 状态（State）
- `products: Product[]`
- `categories: ProductCategory[]`
- `loading: boolean`、`error: boolean`
- `selectedCategory: number | null`
- `selectedCategoryObj: ProductCategory | null`
- `searchQuery: string`
- `showFeaturedOnly: boolean`
- `currentView: 'category' | 'all'`（默认 `all`）
- `expandedCategories: Record<string|number, boolean>`

## 服务与接口（Services & APIs）
- `productService.getProducts()` → GET `/api/products/`
- `productService.getCategories()` → GET `/api/product-categories/`
- `productService.searchProducts(query)` → GET `/api/products/?search=`（用于后续增强）
- `productService.getCategoryTree()` → GET `/api/product-categories/tree/`（用于选择器懒加载）

注意：后端 `ProductViewSet` 支持按 `slug`。目前前端列表默认不带分页参数，推荐后续加入 `page/page_size` 约定。

## 交互（Interactions）
- 切换视图：更新 `currentView`
- 分类选择：更新 `selectedCategoryObj`，触发 `filterProducts()`
- 搜索输入：`debouncedSearch` 300ms 防抖，触发 `filterProducts()`
- 特色勾选：触发 `filterProducts()`
- 重置筛选：`resetFilters()` 清空所有条件
- 查看详情：`viewProductDetails(product)` → 跳转 `/products/:slug`

## 过滤逻辑（Filtering）
- 分类：`product.category === selectedCategory`
- 特色：`product.is_featured === true`（当 `showFeaturedOnly` 勾选）
- 搜索：在 `name_zh/name_en/description_zh/description_en` 中包含 `query`

## i18n 约定（i18n Keys）
- `products.title`
- `products.description`
- `products.viewByCategory`
- `products.viewAllProducts`
- `products.search`
- `products.featured`
- `products.totalProducts`
- `products.filteredByCategory`
- `products.searchResultsFor`
- `products.currentView`
- `products.products`
- `products.uncategorized`
- `products.noProductsFound`
- `common.loading` `common.error` `common.reset`

## 空态与错误（Empty & Error）
- `loading=true` 显示 `el-alert` 提示加载中
- `error=true` 显示 `el-empty` 错误
- 过滤结果为空显示 `el-empty`

## 验收标准（Acceptance Criteria）
- 列表加载并显示；可按分类/搜索/是否特色过滤
- 分类视图可展开/收起；统计栏正确展示
- 点击产品进入详情页 `/products/:slug`

## 测试（Tests）
- 过滤组合用例（分类+搜索+特色）
- 视图切换状态保持
- 空数据渲染与错误处理
- i18n 文案正确加载

## 时序（Sequence）
```mermaid
sequenceDiagram
  participant UI
  participant FE as productsService
  participant BE as DRF
  UI->>FE: load products & categories
  FE->>BE: GET /api/products/
  BE-->>FE: 200 products
  FE->>BE: GET /api/product-categories/
  BE-->>FE: 200 categories
  FE-->>UI: render grid/groups
```
