export interface AboutContent {
  id: number
  section_type: 'company_intro' | 'development_history' | 'core_values'
  title_zh: string
  title_en: string
  title_de?: string
  title_ru?: string
  content_zh: string
  content_en: string
  content_de?: string
  content_ru?: string
  image?: string
  order: number
  is_active: boolean
  created_at: string
  updated_at: string
}