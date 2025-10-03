// 测试语言切换功能
const testLanguageSwitch = async () => {
  // 测试中文
  console.log('Testing Chinese language...')
  let response = await fetch('http://localhost:8000/api/about/')
  let data = await response.json()
  console.log('Chinese title:', data[0].title_zh)
  console.log('Chinese content:', data[0].content_zh.substring(0, 50) + '...')
  
  // 测试英文  
  console.log('\nTesting English language...')
  console.log('English title:', data[0].title_en)
  console.log('English content:', data[0].content_en.substring(0, 50) + '...')
  
  console.log('\nAPI返回的数据包含中英文内容，问题可能在前端渲染或语言检测逻辑')
}

testLanguageSwitch().catch(console.error)