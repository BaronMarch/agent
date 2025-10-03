# Hierarchical Category Select Component

A Vue 3 component for selecting product categories in a hierarchical tree structure.

## Features

- **Hierarchical Navigation**: Browse through multi-level category trees
- **Search Functionality**: Real-time search across all categories
- **Breadcrumb Navigation**: Visual path tracking through category levels
- **Multi-language Support**: Supports both Chinese and English category names
- **Element Plus Integration**: Uses Element Plus UI components
- **TypeScript Support**: Fully typed with TypeScript interfaces

## Props

| Prop | Type | Default | Description |
|------|------|---------|-------------|
| `modelValue` | `number \| null` | `null` | The selected category ID (v-model support) |

## Events

| Event | Payload | Description |
|-------|---------|-------------|
| `update:modelValue` | `number \| null` | Emitted when category selection changes |
| `category-selected` | `(category: ProductCategory \| null, path: ProductCategory[])` | Emitted with full category object and path |

## Usage

### Basic Usage

```vue
<template>
  <HierarchicalCategorySelect
    v-model="selectedCategoryId"
    @category-selected="handleCategorySelection"
  />
</template>

<script setup lang="ts">
import { ref } from 'vue'
import HierarchicalCategorySelect from '@/components/HierarchicalCategorySelect.vue'

const selectedCategoryId = ref<number | null>(null)

const handleCategorySelection = (category, path) => {
  console.log('Selected category:', category)
  console.log('Category path:', path.map(c => c.name_zh).join(' > '))
}
</script>
```

### Integration with Products Page

The component is designed to work seamlessly with the existing Products page:

1. **Replaces flat category select** with hierarchical navigation
2. **Maintains existing filtering logic** - uses category ID for product filtering
3. **Provides enhanced UX** with visual category paths

## API Integration

The component uses the following backend API endpoints:

- `GET /api/product-categories/tree/` - Gets complete category tree with nested children
- `GET /api/product-categories/?parent=<id>` - Gets children of specific parent category

## Category Data Structure

```typescript
interface ProductCategory {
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
```

## Styling

The component uses scoped CSS with BEM-like class naming:

- `.hierarchical-category-select` - Main container
- `.category-dialog-content` - Dialog content area
- `.search-section` - Search input section
- `.breadcrumb` - Breadcrumb navigation
- `.category-list` - Category items container
- `.category-item` - Individual category item
- `.selected-info` - Selected category display area

## Responsive Design

The component is responsive and works on:
- **Desktop**: Full featured with breadcrumb navigation
- **Tablet**: Optimized layout with adjusted spacing
- **Mobile**: Compact design with vertical stacking

## Localization

Supports multiple languages through Vue I18n:

- `common.searchCategories` - Search placeholder
- `common.noCategoriesFound` - Empty state message
- `common.selectCategory` - Button text
- `common.clear` - Clear selection button
- `common.confirm` - Confirm selection button
- `products.selectedCategory` - Selected category label

## Browser Support

- Chrome 88+
- Firefox 85+
- Safari 14+
- Edge 88+

## Dependencies

- Vue 3.3+
- Element Plus 2.3+
- Vue I18n 9.0+
- TypeScript 4.9+
- Lodash-es (for debouncing)

## Development

### Running Tests

```bash
npm test -- HierarchicalCategorySelect.spec.ts
```

### Component Structure

```
HierarchicalCategorySelect.vue
├── Template
│   ├── Trigger Button
│   ├── Dialog
│   │   ├── Search Input
│   │   ├── Breadcrumb Navigation
│   │   ├── Category List
│   │   └── Footer Actions
│   └── Selected Info Display
├── Script
│   ├── TypeScript Interfaces
│   ├── Component Props & Events
│   ├── Category Management Logic
│   ├── Search & Filtering
│   └── API Integration
└── Style
    ├── Main Styles
    ├── Responsive Design
    └── Element Plus Overrides
```

## Future Enhancements

- [ ] Lazy loading of subcategories
- [ ] Category icons support
- [ ] Customizable styling via CSS variables
- [ ] Virtual scrolling for large category trees
- [ ] Keyboard navigation support
- [ ] Category creation/editing integration