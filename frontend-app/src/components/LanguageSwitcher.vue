<template>
  <el-select 
    v-model="currentLocale" 
    @change="changeLocale"
    size="small"
    style="width: 140px"
  >
    <el-option 
      :label="'🇨🇳 ' + ($t && $t('common.chinese') ? $t('common.chinese') : '中文')" 
      value="zh-CN" 
    />
    <el-option 
      :label="'🇺🇸 ' + ($t && $t('common.english') ? $t('common.english') : '英文')" 
      value="en-US" 
    />
    <el-option 
      :label="'🇩🇪 ' + ($t && $t('common.german') ? $t('common.german') : '德文')" 
      value="de-DE" 
    />
    <el-option 
      :label="'🇷🇺 ' + ($t && $t('common.russian') ? $t('common.russian') : '俄文')" 
      value="ru-RU" 
    />
  </el-select>
</template>

<script setup lang="ts">
import { ref, watch } from 'vue'
import { useI18n } from 'vue-i18n'
import { useAppStore } from '@/stores/app'

const { locale } = useI18n()
const appStore = useAppStore()
const currentLocale = ref(locale.value)

watch(() => appStore.locale, (newLocale) => {
  currentLocale.value = newLocale
  locale.value = newLocale
})

const changeLocale = (newLocale: string) => {
  appStore.setLocale(newLocale)
}
</script>