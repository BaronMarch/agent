<template>
  <div class="hero-carousel">
    <el-carousel 
      :interval="5000" 
      height="500px" 
      indicator-position="outside"
      arrow="always"
    >
      <el-carousel-item v-for="(slide, index) in slides" :key="index">
        <div 
          class="carousel-slide" 
          :style="{ backgroundImage: `url(${slide.image})` }"
        >
          <div class="slide-content">
            <h2 class="slide-title">{{ $t(slide.title) }}</h2>
            <p class="slide-description">{{ $t(slide.description) }}</p>
            <el-button 
              type="primary" 
              size="large" 
              :icon="ArrowRightBold"
              @click="handleSlideAction(slide)"
            >
              {{ $t(slide.buttonText || 'home.learnMore') }}
            </el-button>
          </div>
        </div>
      </el-carousel-item>
    </el-carousel>
  </div>
</template>

<script setup lang="ts">
import { ArrowRightBold } from '@element-plus/icons-vue'
import { useRouter } from 'vue-router'

interface CarouselSlide {
  title: string
  description: string
  image: string
  buttonText?: string
  action?: string
}

const router = useRouter()

const slides: CarouselSlide[] = [
  {
    title: 'home.carousel.innovation.title',
    description: 'home.carousel.innovation.description',
    image: '/carousel/innovation-bg.jpg',
    buttonText: 'home.exploreProducts',
    action: '/products'
  },
  {
    title: 'home.carousel.quality.title',
    description: 'home.carousel.quality.description', 
    image: '/carousel/quality-bg.jpg',
    buttonText: 'home.learnAboutUs',
    action: '/about'
  },
  {
    title: 'home.carousel.service.title',
    description: 'home.carousel.service.description',
    image: '/carousel/service-bg.jpg',
    buttonText: 'home.contactUs',
    action: '/contact'
  }
]

const handleSlideAction = (slide: CarouselSlide) => {
  if (slide.action) {
    router.push(slide.action)
  }
}
</script>

<style scoped>
.hero-carousel {
  width: 100%;
  margin-bottom: var(--spacing-xl);
}

.carousel-slide {
  height: 100%;
  background-size: cover;
  background-position: center;
  background-repeat: no-repeat;
  display: flex;
  align-items: center;
  justify-content: center;
  position: relative;
}

.carousel-slide::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: linear-gradient(
    135deg, 
    rgba(0, 0, 0, 0.6) 0%, 
    rgba(0, 0, 0, 0.4) 50%, 
    rgba(0, 0, 0, 0.6) 100%
  );
  z-index: 1;
}

.slide-content {
  text-align: center;
  color: white;
  z-index: 2;
  position: relative;
  max-width: 800px;
  padding: 0 var(--spacing-md);
  margin-top: 100px; /* 下移内容区域 */
}

.slide-title {
  font-size: 3rem;
  font-weight: 700;
  margin-bottom: var(--spacing-md);
  line-height: 1.2;
  position: relative;
  display: inline-block;
  color: #d4af37; /* 金色 */
  text-shadow: 
    0 0 10px rgba(212, 175, 55, 0.8),
    0 0 20px rgba(212, 175, 55, 0.6),
    0 0 30px rgba(212, 175, 55, 0.4),
    2px 2px 8px rgba(0, 0, 0, 0.7);
  animation: goldGlow 3s ease-in-out infinite alternate;
}

@keyframes goldGlow {
  0% {
    text-shadow: 
      0 0 10px rgba(212, 175, 55, 0.8),
      0 0 20px rgba(212, 175, 55, 0.6),
      0 0 30px rgba(212, 175, 55, 0.4),
      2px 2px 8px rgba(0, 0, 0, 0.7);
  }
  100% {
    text-shadow: 
      0 0 15px rgba(212, 175, 55, 1),
      0 0 25px rgba(212, 175, 55, 0.8),
      0 0 35px rgba(212, 175, 55, 0.6),
      2px 2px 10px rgba(0, 0, 0, 0.8);
  }
}

.slide-description {
  font-size: 1.4rem;
  margin-bottom: var(--spacing-xl);
  opacity: 0.95;
  text-shadow: 1px 1px 4px rgba(0, 0, 0, 0.5);
  line-height: 1.6;
}

.slide-content .el-button {
  background: linear-gradient(135deg, var(--primary-gold), #d4af37);
  border: none;
  border-radius: var(--border-radius-lg);
  padding: var(--spacing-md) var(--spacing-xl);
  font-size: 1.1rem;
  font-weight: 600;
  box-shadow: var(--shadow-lg);
  transition: all 0.3s ease;
}

.slide-content .el-button:hover {
  transform: translateY(-2px);
  box-shadow: var(--shadow-xl);
  background: linear-gradient(135deg, #d4af37, var(--primary-gold));
}

/* 增大轮播箭头 */
:deep(.el-carousel__arrow) {
  width: 50px !important;
  height: 50px !important;
  font-size: 20px !important;
  background: rgba(212, 175, 55, 0.8) !important;
  border: 2px solid var(--primary-gold) !important;
}

:deep(.el-carousel__arrow:hover) {
  background: var(--primary-gold) !important;
  transform: scale(1.1);
}

/* 响应式设计 */
@media (max-width: 768px) {
  .slide-title {
    font-size: 2rem;
  }
  
  .slide-description {
    font-size: 1.1rem;
  }
  
  .slide-content .el-button {
    padding: var(--spacing-sm) var(--spacing-lg);
    font-size: 1rem;
  }
  
  :deep(.el-carousel__arrow) {
    width: 40px !important;
    height: 40px !important;
    font-size: 16px !important;
  }
}

@media (max-width: 480px) {
  .slide-title {
    font-size: 1.8rem;
  }
  
  .slide-description {
    font-size: 1rem;
    margin-bottom: var(--spacing-lg);
  }
}
</style>