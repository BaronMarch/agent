# Bounded Context Catalog

> 快速导航：先阅读 `docs/ddd/overview.md`，再按需加载下列上下文条目。统一术语参见 `docs/GLOSSARY.md`，执行流程参考 `docs/agents/CONTEXT_AGENT.md`。

## Catalog (产品目录)
- 职责：维护产品主数据、分类树、批量导入流程。
- 聚合根：`Product`、`ProductCategory`、`ImportTask`。
- 领域服务：产品发布、分类树同步、批量导入验证。
- 主要接口：`backend/cms/views.py` 中的 `ProductViewSet`、`ProductCategoryViewSet`；`frontend-app/src/services/products.ts`、`frontend-app/src/views/Products.vue`、`frontend-app/src/views/ProductDetail.vue`。
- 依赖：读取 `Media` 元数据（产品图库），与 `Identity` 的 Session+CSRF 鉴权。
- 领域事件：`ProductPublished`、`CategoryTreeUpdated`。
- 参考文档：聚合规格 `docs/ddd/aggregates/catalog.md`；模块规格 `docs/modules/spec-frontend-products.md`、`docs/modules/spec-backend-products.md`

## Cart (采购清单)
- 职责：管理用户购物车、合并本地与服务器数据、导出询价。
- 聚合根：`Cart`。
- 领域服务：购物车合并、导入留言、批量同步。
- 主要接口：`backend/cms/views.py` 中的 `CartViewSet`；`frontend-app/src/stores/cart.ts`、`frontend-app/src/components/ProductCard.vue`、`frontend-app/src/views/Contact.vue`。
- 依赖：依赖 `Catalog` 的产品数据、`Identity` 鉴权、`Communication` 导入留言。
- 领域事件：`CartSynchronized`、`CartItemRemoved`。
- 参考文档：聚合规格 `docs/ddd/aggregates/cart.md`；模块规格 `docs/modules/spec-frontend-cart.md`、`docs/modules/spec-backend-cart.md`

## Communication (客户交流)
- 职责：处理客户留言、站内信、速率限制与降级。
- 聚合根：`Message`、`UserMessage`。
- 领域服务：留言提交校验、速率限制策略、未读统计。
- 主要接口：`backend/cms/views.py` 中的 `MessageViewSet`、`UserMessageViewSet`；`frontend-app/src/services/messages.ts`、`frontend-app/src/services/user-messages.ts`、`frontend-app/src/views/user/UserMessages.vue`。
- 依赖：读取 `Cart` 导出的产品清单、`Content` 的联系信息、`Identity` 鉴权。
- 领域事件：`MessageSubmitted`、`UserMessageDelivered`。
- 参考文档：聚合规格 `docs/ddd/aggregates/communication.md`；模块规格 `docs/modules/spec-frontend-user-messages.md`、`docs/modules/spec-backend-messages.md`

## Content (企业内容)
- 职责：管理公司 CMS 页面、关于我们段落、多语言联系信息。
- 聚合根：`Page`、`AboutSection`、`ContactInfo`。
- 领域服务：内容发布、排序与 visibility 控制、多语言回退。
- 主要接口：`backend/cms/views.py` 中的 `PageViewSet`、`AboutViewSet`、`ContactInfoViewSet`；`frontend-app/src/views/About.vue`、`frontend-app/src/views/Contact.vue`、`frontend-app/src/services/api.ts`。
- 依赖：引用 `Media` 资源、共用 `Identity` 鉴权。
- 领域事件：`ContentPublished`、`ContactInfoChanged`。
- 参考文档：聚合规格 `docs/ddd/aggregates/content.md`；模块规格 `docs/modules/spec-frontend-about.md`、`docs/modules/spec-frontend-contact.md`、`docs/modules/spec-backend-pages.md`

## Media (多媒体资产)
- 职责：处理媒体上传、校验、元数据与权限。
- 聚合根：`MediaAsset`。
- 领域服务：上传校验、重名检测、缩略图与统计。
- 主要接口：`backend/cms/views.py` 中的 `MediaViewSet`；`frontend-app/src/services/media.ts`。
- 依赖：为 `Catalog`、`Content` 提供资源；依赖 `Identity` 鉴权。
- 领域事件：`MediaUploaded`、`MediaDeleted`。
- 参考文档：聚合规格 `docs/ddd/aggregates/media.md`；模块规格 `docs/modules/spec-frontend-media.md`、`docs/modules/spec-backend-media.md`

## Identity (身份鉴权)
- 职责：提供用户、会话、权限控制与 CSRF 防护。
- 聚合根：`User`、`Session`。
- 领域服务：登录、登出、会话刷新、权限判定。
- 主要接口：`backend/cms/views.py` 中的 `/api/users/login|logout|me/` 端点；`frontend-app/src/services/auth.ts`、`frontend-app/src/stores/auth.ts`、`frontend-app/src/services/api.ts`。
- 依赖：所有上下文均依赖身份上下文进行鉴权与权限控制。
- 领域事件：`UserAuthenticated`、`SessionExpired`。
- 参考文档：聚合规格 `docs/ddd/aggregates/identity.md`；模块规格 `docs/modules/spec-frontend-auth.md`、`docs/modules/security-module.md`
