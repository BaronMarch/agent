# Frontend Spec: 产品详情页（ProductDetail.vue）

基于 `frontend-app/src/views/ProductDetail.vue` 与 `src/services/products.ts`、`src/stores/cart.ts`。

## 路由（Route）
- path: `/products/:slug`
- name: `ProductDetail`
- params: `{ slug: string }`（优先使用 `slug`；失败时回退 `id` 解析）

## 页面结构与组件（Components）
- 面包屑：`<BreadcrumbNav :items="breadcrumbItems" />`
- Loading/Error/Empty：`el-alert`（loading）、`el-empty`（error）
- 主体（product-detail-content）
  - 左侧图片区
    - 主图显示与占位（`getProductMainImage` / `image-placeholder`）
    - 图库缩略图 `product.gallery_images[]`，点击切换 `currentImageIndex`
    - 图片导航（上一张/下一张）与计数
  - 右侧信息区
    - 标题：`getProductName(product)`（按 `locale`）
    - 标签：分类名 `product.category_name`、`is_featured`
    - 价格：存在时显示
    - 描述：`getProductDescription(product)`（按 `locale`）
    - 规格：`getProductSpecificationsText(product)`（按 `locale`）
    - 行动区：加入采购清单（`useCartStore.addItem`）、联系咨询（跳转 `Contact`）与返回
- 相关产品（related-products）
  - 取同分类3条以内，卡片标题、主图、价格

## 状态（State）
- `product: Product | null`
- `relatedProducts: Product[]`
- `categories: ProductCategory[]`
- `loading: boolean`、`error: boolean`
- 图片相关：`imageLoadError: boolean`、`imageLoading: boolean`、`currentImageIndex: number`

## 服务与接口（Services & APIs）
- 详情：`productService.getProductBySlug(slug)` → GET `/api/products/:slug/`
  - 失败回退：`productService.getProductById(id)`（内部先试 `/api/products/:id/`，失败再 `/api/products/?search=id`）
- 列表：`productService.getProducts()` → 获取相关产品
- 分类：`productService.getCategories()`

## 交互与行为（Interactions）
- 加入采购清单：`cartStore.addItem(product, 1)` → `ElMessage.success`
- 联系关于产品：路由跳转 `{ name: 'Contact', query: { product: getProductName(product) } }`
- 图片切换：点击缩略图或使用上一张/下一张；预加载相邻图片 `preloadAdjacentImages()`
- 错误处理：图片加载错误设置 `imageLoadError`，隐藏主图

## i18n 约定（i18n Keys）
- `common.loading`、`common.error`、`common.back`
- `products.noImage`、`products.featured`、`products.price`、`products.description`、`products.specificationsLabel`、`products.relatedProducts`
- `cart.addToCart`

## 空态与错误（Empty & Error）
- `loading=true` 显示加载
- `error=true` 显示错误空态
- 当无 `main_image_data` 且无 `gallery_images` 时显示图片占位

## 验收标准（Acceptance Criteria）
- 通过 `slug` 能加载产品详情，回退 `id` 逻辑生效
- 图库可切换、计数与预加载正常；图片错误有降级
- 相关产品筛选同类目且不包含当前产品
- 操作按钮生效（加入清单、联系、返回）

## 测试（Tests）
- slug 正常、slug 404 回退 id、id 非法
- 图库切换、预加载触发、错误占位
- 加入清单动作调用与提示

## 时序（Sequence）
```mermaid
sequenceDiagram
  participant UI
  participant FE as productsService
  participant BE as DRF
  UI->>FE: getProductBySlug(slug)
  FE->>BE: GET /api/products/:slug
  alt 200
    BE-->>FE: product
  else 404
    FE->>FE: parseInt(slug)
    FE->>BE: GET /api/products/:id (try)
    BE-->>FE: 404
    FE->>BE: GET /api/products/?search=id
    BE-->>FE: [product]
  end
  FE-->>UI: render
```
