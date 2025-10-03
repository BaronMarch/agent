const axios = require('axios');

async function testAPI() {
  try {
    console.log('Testing products API...');
    const productsResponse = await axios.get('http://localhost:8000/api/products/');
    console.log('Products API success:', productsResponse.data.length, 'products found');
    
    console.log('\nTesting messages API...');
    const messageResponse = await axios.post('http://localhost:8000/api/messages/', {
      name: '测试用户',
      email: 'test@example.com',
      content: '测试留言内容'
    });
    console.log('Messages API success:', messageResponse.data);
    
  } catch (error) {
    console.error('API Error:', error.response?.data || error.message);
  }
}

testAPI();