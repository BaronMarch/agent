# Backend Spec: 采购清单/购物车（Cart）

涵盖 `CartViewSet` 与 `CartSerializer` 的接口契约与用例。

## 数据模型（Model）
- `Cart`：`id,user,product,quantity,notes,created_at,updated_at`
  - 只读唯一性：`unique_together = ['user','product']`

## 序列化（Serializer）
- `CartSerializer`
  - 读：`product_name_zh,product_name_en,product_slug,product_price`
  - 写：`user(只读自动注入), product, quantity(默认1), notes`

## 权限（Permissions）
- 所有端点需登录：`permissions.IsAuthenticated`
- 查询集：仅返回当前用户的购物车项 `get_queryset()`

## 端点（Endpoints）
- 列表：`GET /api/cart/` → 当前用户清单
- 创建：`POST /api/cart/` → body: `{ product, quantity?, notes? }`
- 更新：`PATCH /api/cart/:id/`
- 删除：`DELETE /api/cart/:id/`
- 从本地同步：`POST /api/cart/sync_from_local/` → `{ items: [{ product: { id }, quantity, notes? }] }`
- 合并本地：`GET /api/cart/merge_with_local/?local_items=<json>` → 返回合并结果

## 行为（Behavior）
- 创建/更新自动注入 `user=self.request.user`
- `sync_from_local`：清空当前用户购物车后按传入 items 重建
- `merge_with_local`：以服务器为准，添加本地独有项

## 错误与边界（Edge Cases）
- 产品不存在：跳过或返回错误（当前实现对同步/合并中不存在产品 `continue` 忽略）
- 数量最小值：建议前端与序列化器共同校验 `quantity>=1`

## 验收标准（Acceptance Criteria）
- 未登录访问返回 401
- 登录用户仅能看到/修改自己的购物车项
- 同步/合并逻辑符合约定，结果可序列化显示产品信息字段

## 测试（Tests）
- 鉴权与多用户隔离
- 同步清空后重建，数量与备注正确
- 合并仅添加本地独有项，不覆盖服务器已有项

## 时序（Sequence）
```mermaid
sequenceDiagram
  participant FE
  participant API as DRF CartViewSet
  FE->>API: GET /api/cart/
  API-->>FE: 200 [items]
  FE->>API: POST /api/cart/ {product, quantity}
  API-->>FE: 201 item
  FE->>API: POST /api/cart/sync_from_local {items}
  API-->>FE: 201 [items]
```
