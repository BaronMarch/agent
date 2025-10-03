export interface ProductCategory {
  id: number
  name_zh: string
  name_en: string
  slug: string
  description_zh: string
  description_en: string
  order: number
  is_active: boolean
  parent?: number | null
  children?: ProductCategory[]
}

export interface CategoryTreeNode extends ProductCategory {
  level: number
  expanded: boolean
  selected: boolean
  children?: CategoryTreeNode[]
  parentNode?: CategoryTreeNode | null
}

export interface CategorySelection {
  category: ProductCategory
  path: ProductCategory[]
  fullPath: string
}