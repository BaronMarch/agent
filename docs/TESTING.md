# 测试指南（Testing Guide）

## 测试金字塔（Testing Pyramid）
- 单元测试（Unit）
- 集成测试（Integration）
- 端到端（E2E）与回归（Regression）
- 性能与安全（Performance & Security）

## 工具（Tools）
- 后端：Django TestCase / pytest（可选）
- 前端：Vitest/Cypress（可选）

## 覆盖率（Coverage）
- 关键模块设置最低覆盖率门槛
- 在 CI（GitHub Actions）中自动执行

## 相关文档（Related Docs）
- [DEVELOPMENT.md](./DEVELOPMENT.md)
- [DEPLOYMENT.md](./DEPLOYMENT.md)

---

## 后端测试（Django + DRF）
- 运行命令：
  - `python manage.py test`
  - 指定应用：`python manage.py test cms.tests.test_products`
- 样例（产品 API）：
```python
from django.test import TestCase
from rest_framework.test import APIClient

class ProductApiTests(TestCase):
    def setUp(self):
        self.client = APIClient()

    def test_list_products_ok(self):
        resp = self.client.get('/api/products/')
        self.assertEqual(resp.status_code, 200)
        # 若启用分页则断言 results 字段
        if isinstance(resp.data, dict):
            self.assertIn('results', resp.data)
```
- 覆盖率（可选）：`coverage run manage.py test && coverage html`

## 前端测试（Vitest / Cypress）
- 单元（Vitest）：
```ts
import { describe, it, expect } from 'vitest'
import { getFileTypeDisplay } from '@/services/media'

describe('media utils', () => {
  it('shows image for jpg', () => {
    expect(getFileTypeDisplay('image/jpeg')).toBe('image')
  })
})
```
- E2E（Cypress，示例步骤）：
  - 访问 `/products`
  - 搜索关键词，断言卡片数量变化
  - 点击进入详情，断言标题存在

## 测试数据（Fixtures/Factories）
- 后端：`fixtures/` 或 factory_boy
- 前端：`mocks/`（API 响应样本），可配合 Storybook/组件测试

## CI 集成
- `docs/.github/workflows/backend-ci.yml` 与 `integration-ci.yml` 已包含后端检查与可选测试
- 可扩展：在前端 job 中新增 `npm run test`，在后端 job 中设置覆盖率门槛

## 验收与回归清单（Acceptance & Regression）
- 列表页：分页/过滤/空态/错误态
- 详情页：加载/降级/相关项
- 购物车：增删改查、合并/同步、清空回滚
- 留言：校验/提交/限速
- 媒体：上传大小/类型/删除权限
