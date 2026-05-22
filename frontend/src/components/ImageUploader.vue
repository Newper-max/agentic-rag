<template>
  <div class="image-uploader">
    <div v-if="previewUrl" class="image-preview">
      <img :src="previewUrl" alt="Preview" />
      <button class="remove-btn" @click="removeImage" title="移除图片">×</button>
    </div>
    
    <div v-else class="upload-zone" @click="triggerUpload">
      <div class="upload-content">
        <span class="upload-icon">🖼️</span>
        <p>点击上传图片</p>
        <small>支持 PNG, JPG, GIF (最大 10MB)</small>
      </div>
      <input
        type="file"
        ref="fileInput"
        @change="handleFileSelect"
        accept="image/*"
        hidden
      />
    </div>
    
    <div v-if="previewUrl" class="query-input">
      <input
        v-model="query"
        type="text"
        :placeholder="placeholder"
        @keyup.enter="submitQuery"
      />
      <button @click="submitQuery" :disabled="!query || loading">
        {{ loading ? '分析中...' : '发送' }}
      </button>
    </div>
  </div>
</template>

<script>
export default {
  name: 'ImageUploader',
  
  emits: ['upload', 'error', 'response'],
  
  props: {
    placeholder: {
      type: String,
      default: '关于这张图片，你想问什么？'
    },
    maxSize: {
      type: Number,
      default: 10 * 1024 * 1024
    }
  },
  
  data() {
    return {
      selectedFile: null,
      previewUrl: null,
      query: '',
      loading: false
    }
  },
  
  methods: {
    triggerUpload() {
      this.$refs.fileInput.click()
    },
    
    handleFileSelect(event) {
      const file = event.target.files[0]
      if (!file) return
      
      if (!this.validateFile(file)) return
      
      this.selectedFile = file
      this.previewUrl = URL.createObjectURL(file)
    },
    
    validateFile(file) {
      if (file.size > this.maxSize) {
        this.$emit('error', '文件过大，请选择小于 10MB 的图片')
        return false
      }
      
      const allowedTypes = ['image/png', 'image/jpeg', 'image/gif', 'image/webp']
      if (!allowedTypes.includes(file.type)) {
        this.$emit('error', '不支持的图片格式')
        return false
      }
      
      return true
    },
    
    async submitQuery() {
      if (!this.query.trim() || !this.selectedFile || this.loading) return
      
      this.loading = true
      
      try {
        const formData = new FormData()
        formData.append('image', this.selectedFile)
        formData.append('query', this.query)
        
        const response = await fetch('http://127.0.0.1:8000/api/vision/query', {
          method: 'POST',
          body: formData
        })
        
        const data = await response.json()
        
        if (data.success) {
          this.$emit('response', data)
          this.reset()
        } else {
          this.$emit('error', data.error || '图片理解失败')
        }
      } catch (error) {
        console.error('图片理解失败:', error)
        this.$emit('error', '图片理解服务不可用，请确保后端服务已启动')
      } finally {
        this.loading = false
      }
    },
    
    removeImage() {
      this.selectedFile = null
      if (this.previewUrl) {
        URL.revokeObjectURL(this.previewUrl)
        this.previewUrl = null
      }
      this.query = ''
    },
    
    reset() {
      if (this.$refs.fileInput) {
        this.$refs.fileInput.value = ''
      }
      this.removeImage()
    }
  },
  
  beforeUnmount() {
    if (this.previewUrl) {
      URL.revokeObjectURL(this.previewUrl)
    }
  }
}
</script>

<style scoped>
.image-uploader {
  display: flex;
  flex-direction: column;
  gap: 12px;
  max-width: 400px;
}

.upload-zone {
  padding: 32px;
  border: 2px dashed #ddd;
  border-radius: 12px;
  background: #fafafa;
  cursor: pointer;
  transition: all 0.3s ease;
  text-align: center;
}

.upload-zone:hover {
  border-color: #667eea;
  background: #f0f0ff;
}

.upload-content {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
}

.upload-icon {
  font-size: 2.5rem;
}

.upload-content p {
  font-size: 1rem;
  color: #333;
  margin: 0;
}

.upload-content small {
  font-size: 0.8rem;
  color: #999;
}

.image-preview {
  position: relative;
  border-radius: 12px;
  overflow: hidden;
  background: #f5f5f5;
}

.image-preview img {
  width: 100%;
  max-height: 300px;
  object-fit: contain;
  display: block;
}

.remove-btn {
  position: absolute;
  top: 8px;
  right: 8px;
  width: 32px;
  height: 32px;
  border: none;
  border-radius: 50%;
  background: rgba(0, 0, 0, 0.6);
  color: white;
  font-size: 1.2rem;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.2s;
}

.remove-btn:hover {
  background: rgba(239, 83, 80, 0.9);
  transform: scale(1.1);
}

.query-input {
  display: flex;
  gap: 8px;
}

.query-input input {
  flex: 1;
  padding: 10px 16px;
  border: 2px solid #e0e0e0;
  border-radius: 24px;
  font-size: 0.95rem;
  transition: all 0.3s;
}

.query-input input:focus {
  outline: none;
  border-color: #667eea;
}

.query-input button {
  padding: 10px 24px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border: none;
  border-radius: 24px;
  cursor: pointer;
  font-size: 0.95rem;
  font-weight: 500;
  transition: all 0.3s;
  white-space: nowrap;
}

.query-input button:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4);
}

.query-input button:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}
</style>
