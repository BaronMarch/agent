# Frontend Spec: 关于我们页（About.vue）

基于 `frontend-app/src/views/About.vue`、`stores/about.ts`、`stores/app.ts`。

## 路由（Route）
- path: `/about`
- name: `About`

## 页面结构与组件（Components）
- 页头：`about.title`、`about.description`
- 加载骨架：`el-skeleton`
- 错误态：`el-result` + 重试按钮
- 内容区块：
  - 公司简介 section（`company_intro`）
    - 标题/正文按语言本地化
    - 可选图片（`el-image`）
  - 发展历程时间轴（`development_history`）
    - `el-timeline`/`el-timeline-item` 列表，按 `order` 升序
  - 核心价值观（`core_values`）
    - `el-row`/`el-col` 三栏卡片，内容本地化

## 状态（State）
- `loading: boolean`
- `error: string`
- `aboutStore.aboutContent: Array<AboutItem>`（由 `useAboutStore()` 提供）
- 语言：`appStore.locale`（影响标题与正文选择）

## 服务与数据（Data Source）
- 通过 `aboutStore.fetchAboutContent()` 拉取 About 内容（内部对接后端 `AboutViewSet` → `GET /api/about/`）
- AboutItem 字段：`section_type,title_zh/en/de/ru,content_zh/en/de/ru,image,order`

## 本地化策略（i18n Strategy）
- 标题：`title_zh | title_en | title_de | title_ru` 依语言 Fallback 规则：
  - zh → `zh`
  - de → `de || en || zh`
  - ru → `ru || en || zh`
  - 其他 → `en || zh`
- 正文：同上（`content_*`）

## 交互（Interactions）
- 点击“重试” → `fetchAboutData()` 再次加载
- 监听 `appStore.locale`，仅重算不复取（数据已包含多语言字段）

## i18n 约定（i18n Keys）
- `about.title`
- `about.description`
- `about.developmentHistory`
- `about.coreValues`
- `common.error`
- `common.retry`

## 验收标准（Acceptance Criteria）
- 三类 section 能根据 `section_type` 正确分区呈现
- 本地化 Fallback 符合规则
- 错误态可重试，加载态有骨架屏

## 测试（Tests）
- 语言切换后标题/正文实时更新
- 无 `company_intro`、无图片等空场景
- 时间轴排序正确
