// 测试首页产品缩略图显示
const testHomepageImages = async () => {
  console.log('测试首页产品缩略图显示...')
  
  try {
    // 1. 获取产品列表
    console.log('\n1. 获取产品列表...')
    const productsResponse = await fetch('http://localhost:8001/api/products/')
    const products = await productsResponse.json()
    console.log('✅ 获取到', products.length, '个产品')
    
    // 2. 检查每个产品的主图
    console.log('\n2. 检查产品主图数据...')
    products.forEach((product, index) => {
      console.log(`  产品 ${index + 1}: ${product.name_zh}`)
      console.log(`    主图ID: ${product.main_image}`)
      console.log(`    主图数据: ${product.main_image_data ? '有' : '无'}`)
      
      if (product.main_image_data && product.main_image_data.file) {
        console.log(`    图片文件: ${product.main_image_data.file}`)
        console.log(`    图片类型: ${product.main_image_data.file_type}`)
      } else {
        console.log('    ⚠️  无主图数据')
      }
    })
    
    // 3. 测试图片可访问性
    console.log('\n3. 测试图片可访问性...')
    for (const product of products) {
      if (product.main_image_data && product.main_image_data.file) {
        const imageUrl = `http://localhost:8001${product.main_image_data.file}`
        try {
          const imageResponse = await fetch(imageUrl)
          console.log(`   ${product.name_zh}: ${imageResponse.status} ${imageResponse.statusText}`)
        } catch (error) {
          console.log(`   ${product.name_zh}: ❌ 无法访问 - ${error.message}`)
        }
      }
    }
    
    console.log('\n🎉 首页产品图片测试完成！')
    
  } catch (error) {
    console.error('❌ 测试失败:', error)
  }
}

// 运行测试
testHomepageImages()