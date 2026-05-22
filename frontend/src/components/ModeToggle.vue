<template>
  <div class="mode-toggle-container">
    <button 
      class="mode-toggle-btn"
      @click="toggleMode"
      :class="{ 'is-rag': isRAGMode }"
      :title="isRAGMode ? '切换到 AI 助手模式' : '切换到 RAG 文档问答模式'"
    >
      <div class="toggle-track">
        <div class="mode-option openclaw">
          <span class="mode-icon">🤖</span>
          <span class="mode-label">AI助手</span>
        </div>
        
        <div class="slider" :class="{ 'slide-right': isRAGMode }"></div>
        
        <div class="mode-option rag">
          <span class="mode-icon">📚</span>
          <span class="mode-label">文档问答</span>
        </div>
      </div>
      
      <div class="particles" v-if="animating">
        <span 
          v-for="i in 8" 
          :key="i" 
          class="particle"
          :style="getParticleStyle(i)"
        >
          ✨
        </span>
      </div>
    </button>
    
    <transition name="fade-slide">
      <div class="mode-description" :key="currentMode">
        <div class="desc-icon">{{ currentMode === 'openclaw' ? '🔧' : '📄' }}</div>
        <div class="desc-text">
          {{ currentMode === 'openclaw' 
              ? '强大的 AI 助手，可以执行命令、操作文件' 
              : '基于文档的智能问答，所有回答都来自您的文档' }}
        </div>
      </div>
    </transition>
  </div>
</template>

<script>
export default {
  name: 'ModeToggle',
  
  props: {
    currentMode: {
      type: String,
      default: 'rag'
    }
  },
  
  emits: ['mode-change'],
  
  data() {
    return {
      animating: false
    }
  },
  
  computed: {
    isRAGMode() {
      return this.currentMode === 'rag'
    },
    nextMode() {
      return this.currentMode === 'rag' ? 'openclaw' : 'rag'
    }
  },
  
  methods: {
    toggleMode() {
      if (this.animating) return
      
      this.animating = true
      
      setTimeout(() => {
        this.animating = false
      }, 800)
      
      this.$emit('mode-change', this.nextMode)
    },
    
    getParticleStyle(index) {
      const angle = (index / 8) * 360
      const delay = index * 0.05
      return {
        '--angle': angle + 'deg',
        '--delay': delay + 's'
      }
    }
  }
}
</script>

<style scoped>
.mode-toggle-container {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 12px;
}

.mode-toggle-btn {
  position: relative;
  padding: 8px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border: none;
  border-radius: 50px;
  cursor: pointer;
  box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4);
  transition: transform 0.3s, box-shadow 0.3s;
}

.mode-toggle-btn:hover {
  transform: scale(1.05);
  box-shadow: 0 6px 20px rgba(102, 126, 234, 0.6);
}

.mode-toggle-btn:active {
  transform: scale(0.95);
}

.toggle-track {
  position: relative;
  display: flex;
  align-items: center;
  background: white;
  border-radius: 40px;
  padding: 8px 16px;
  gap: 8px;
}

.mode-option {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 6px 12px;
  border-radius: 20px;
  z-index: 1;
  transition: color 0.4s;
}

.mode-option.openclaw {
  color: #667eea;
}

.mode-option.rag {
  color: #764ba2;
}

.mode-icon {
  font-size: 1.2rem;
}

.mode-label {
  font-size: 0.85rem;
  font-weight: 600;
}

.slider {
  position: absolute;
  top: 8px;
  left: 8px;
  width: calc(50% - 12px);
  height: calc(100% - 16px);
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-radius: 30px;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: transform 0.4s cubic-bezier(0.68, -0.55, 0.265, 1.55);
  pointer-events: none;
}

.slider.slide-right {
  transform: translateX(100%);
}



.particles {
  position: absolute;
  top: 50%;
  left: 50%;
  pointer-events: none;
}

.particle {
  position: absolute;
  font-size: 0.8rem;
  animation: particle-burst 0.8s ease-out forwards;
  animation-delay: var(--delay);
}

@keyframes particle-burst {
  0% {
    opacity: 1;
    transform: translate(-50%, -50%) rotate(var(--angle)) translateY(0) scale(0);
  }
  100% {
    opacity: 0;
    transform: translate(-50%, -50%) rotate(var(--angle)) translateY(-30px) scale(1);
  }
}

.mode-description {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px 16px;
  background: white;
  border-radius: 20px;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
}

.desc-icon {
  font-size: 1.2rem;
}

.desc-text {
  font-size: 0.85rem;
  color: #666;
}

.fade-slide-enter-active,
.fade-slide-leave-active {
  transition: all 0.3s ease;
}

.fade-slide-enter-from {
  opacity: 0;
  transform: translateY(-10px);
}

.fade-slide-leave-to {
  opacity: 0;
  transform: translateY(10px);
}
</style>
