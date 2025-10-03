import { createRouter, createWebHistory } from 'vue-router'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: '/',
      name: 'Home',
      component: () => import('@/views/Home.vue')
    },
    {
      path: '/products',
      name: 'Products',
      component: () => import('@/views/Products.vue')
    },
    {
      path: '/about',
      name: 'About',
      component: () => import('@/views/About.vue')
    },
    {
      path: '/contact',
      name: 'Contact',
      component: () => import('@/views/Contact.vue')
    },
    {
      path: '/login',
      name: 'Login',
      component: () => import('@/views/登录.vue')
    },
    {
      path: '/register',
      name: 'Register',
      component: () => import('@/views/注册.vue')
    },
    {
      path: '/products/:slug',
      name: 'ProductDetail',
      component: () => import('@/views/ProductDetail.vue')
    },
    {
      path: '/message',
      name: 'Message',
      redirect: '/user/messages'
    },
    {
      path: '/user',
      name: 'UserCenter',
      component: () => import('@/views/user/UserCenter.vue'),
      redirect: '/user/profile',
      children: [
        {
          path: 'profile',
          name: 'UserProfile',
          component: () => import('@/views/user/UserProfile.vue')
        },
        {
          path: 'security',
          name: 'UserSecurity',
          component: () => import('@/views/user/UserSecurity.vue')
        },
        {
          path: 'messages',
          name: 'UserMessages',
          component: () => import('@/views/user/UserMessages.vue')
        },
        {
          path: 'message-history',
          name: 'UserMessageHistory',
          redirect: { name: 'UserMessages', query: { tab: 'sent' } }
        },
        {
          path: 'test-messages',
          name: 'TestMessages',
          component: () => import('@/views/user/TestMessages.vue')
        }
      ]
    }
  ]
})

export default router