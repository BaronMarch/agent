# Frontend Spec: 媒体库（Media）

基于 `frontend-app/src/services/media.ts`、`src/services/api.ts`。

## 场景（Use Cases）
- 列表浏览（含搜索/筛选/分页）
- 详情查看
- 上传/更新/删除（需登录）
- 文件类型统计与重名检查

## 服务（Services）
- `mediaService.getMedia(filters)` → GET `/api/media/?page=&page_size=&search=&file_type=&is_public=&product=` → 返回 `MediaResponse { results,count,next,previous }`
- `mediaService.getMediaById(id)` → GET `/api/media/:id/`
- `mediaService.uploadMedia(file, { name,file_type,is_public,product_id })` → POST `/api/media/`（multipart，需登录）
- `mediaService.updateMedia(id, updates)` → PATCH `/api/media/:id/`
- `mediaService.deleteMedia(id)` → DELETE `/api/media/:id/`
- 其它：`guessFileType(filename)`、`getFileTypeDisplay(fileType)`（前端工具）

## 过滤与分页（Filtering & Pagination）
- `search`（name 模糊）
- `file_type` in `image|video|document`
- `is_public`（布尔）
- `product`（按产品ID）
- `page/page_size` 前端以 `URLSearchParams` 组织

## 鉴权与安全（Auth & Security）
- 读取公开媒体无需登录
- 创建/更新/删除需登录（Session Cookie + CSRF，见 `api.ts` 拦截器）
- 失败分支：`mediaService` 提供模拟数据/模拟成功作为降级（日志警告）

## UI/UX 建议
- 列表：网格/列表切换；文件类型 Tag；缩略图占位
- 过滤栏：类型选择、搜索框、公开/私有切换、按产品过滤
- 详情：大图/预览，元数据展示
- 上传：拖拽/选择，显示大小与类型限制，进度条
- 编辑：名称唯一性提示（可对接 `/check_duplicate`）

## 验收标准（Acceptance Criteria）
- 列表过滤参数正确映射到 URL 查询
- 未登录操作提交创建/更新/删除会被拒绝（401），前端按策略处理
- 上传超过 10MB 或类型不在白名单时前端预校验，后端校验与错误提示一致

## 测试（Tests）
- 各过滤条件组合与分页
- 上传/删除/更新的成功与失败路径
- 模拟数据降级逻辑（离线/后端异常）
