<template>
  <div class="voice-input">
    <button
      :class="['mic-button', { recording: isRecording }]"
      @mousedown="startRecording"
      @mouseup="stopRecording"
      @mouseleave="stopRecording"
      :disabled="!isSupported"
      :title="isSupported ? '按住说话' : '浏览器不支持语音输入'"
    >
      <span class="mic-icon">{{ isRecording ? '🔴' : '🎤' }}</span>
    </button>
    
    <div v-if="isRecording" class="recording-info">
      <span class="duration">{{ formatDuration(recordingDuration) }}</span>
      <span class="waveform">▂▃▅▇</span>
    </div>
    
    <div v-if="recognizedText" class="recognized-text">
      <span class="label">识别结果：</span>
      <span class="text">{{ recognizedText }}</span>
      <button class="retry-btn" @click="clearText" title="清除">×</button>
    </div>
    
    <button
      v-if="audioUrl"
      class="play-button"
      @click="togglePlayback"
      title="播放语音"
    >
      {{ isPlaying ? '⏸️' : '▶️' }}
    </button>
  </div>
</template>

<script>
export default {
  name: 'VoiceInput',
  
  emits: ['recognized', 'error', 'ended'],
  
  data() {
    return {
      isRecording: false,
      isPlaying: false,
      isSupported: false,
      recordingDuration: 0,
      recognizedText: '',
      audioUrl: null,
      mediaRecorder: null,
      audioChunks: [],
      timer: null
    }
  },
  
  mounted() {
    this.checkSupport()
  },
  
  beforeUnmount() {
    this.stopRecording()
    if (this.audioUrl) {
      URL.revokeObjectURL(this.audioUrl)
    }
  },
  
  methods: {
    checkSupport() {
      this.isSupported = !!(
        navigator.mediaDevices && 
        navigator.mediaDevices.getUserMedia
      )
    },
    
    async startRecording() {
      if (!this.isSupported) return
      
      try {
        const stream = await navigator.mediaDevices.getUserMedia({ 
          audio: true 
        })
        
        this.mediaRecorder = new MediaRecorder(stream)
        this.audioChunks = []
        
        this.mediaRecorder.ondataavailable = (e) => {
          this.audioChunks.push(e.data)
        }
        
        this.mediaRecorder.onstop = () => {
          this.sendToServer()
          stream.getTracks().forEach(track => track.stop())
        }
        
        this.mediaRecorder.start()
        this.isRecording = true
        this.startDurationTimer()
        
      } catch (error) {
        console.error('无法访问麦克风:', error)
        this.$emit('error', '无法访问麦克风，请检查权限设置')
      }
    },
    
    stopRecording() {
      if (this.mediaRecorder && this.isRecording) {
        this.mediaRecorder.stop()
        this.isRecording = false
        this.stopDurationTimer()
      }
    },
    
    startDurationTimer() {
      this.recordingDuration = 0
      this.timer = setInterval(() => {
        this.recordingDuration++
      }, 1000)
    },
    
    stopDurationTimer() {
      if (this.timer) {
        clearInterval(this.timer)
        this.timer = null
      }
    },
    
    async sendToServer() {
      const audioBlob = new Blob(this.audioChunks, { type: 'audio/webm' })
      this.audioUrl = URL.createObjectURL(audioBlob)
      
      const formData = new FormData()
      formData.append('audio', audioBlob, 'recording.webm')
      
      try {
        const response = await fetch('http://127.0.0.1:8000/api/speech/recognize', {
          method: 'POST',
          body: formData
        })
        
        const data = await response.json()
        
        if (data.success) {
          this.recognizedText = data.text
          this.$emit('recognized', this.recognizedText)
        } else {
          this.$emit('error', data.error || '语音识别失败')
        }
      } catch (error) {
        console.error('语音识别失败:', error)
        this.$emit('error', '语音识别服务不可用，请确保后端服务已启动')
      }
    },
    
    clearText() {
      this.recognizedText = ''
      if (this.audioUrl) {
        URL.revokeObjectURL(this.audioUrl)
        this.audioUrl = null
      }
    },
    
    togglePlayback() {
      if (!this.audioUrl) return
      
      if (this.isPlaying) {
        this.stopPlayback()
      } else {
        this.startPlayback()
      }
    },
    
    startPlayback() {
      if (!this.audioUrl) return
      
      const audio = new Audio(this.audioUrl)
      
      audio.onended = () => {
        this.isPlaying = false
        this.$emit('ended')
      }
      
      audio.play()
      this.isPlaying = true
    },
    
    stopPlayback() {
      const audio = new Audio(this.audioUrl)
      audio.pause()
      audio.currentTime = 0
      this.isPlaying = false
    },
    
    formatDuration(seconds) {
      const mins = Math.floor(seconds / 60)
      const secs = seconds % 60
      return `${mins}:${secs.toString().padStart(2, '0')}`
    }
  }
}
</script>

<style scoped>
.voice-input {
  display: flex;
  align-items: center;
  gap: 12px;
}

.mic-button {
  width: 44px;
  height: 44px;
  border: none;
  border-radius: 50%;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  font-size: 1.2rem;
  cursor: pointer;
  transition: all 0.3s ease;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4);
}

.mic-button:hover:not(:disabled) {
  transform: scale(1.1);
  box-shadow: 0 6px 20px rgba(102, 126, 234, 0.6);
}

.mic-button:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.mic-button.recording {
  background: linear-gradient(135deg, #ef5350 0%, #e53935 100%);
  animation: pulse 1s infinite;
}

@keyframes pulse {
  0%, 100% { transform: scale(1); }
  50% { transform: scale(1.05); }
}

.recording-info {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px 16px;
  background: #fff3e0;
  border-radius: 20px;
  font-size: 0.9rem;
}

.duration {
  color: #e65100;
  font-weight: 600;
}

.waveform {
  color: #ff9800;
  animation: wave 0.5s infinite;
}

@keyframes wave {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.5; }
}

.recognized-text {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px 16px;
  background: #e8f5e9;
  border-radius: 20px;
  font-size: 0.9rem;
  max-width: 300px;
}

.label {
  color: #2e7d32;
  font-weight: 500;
  flex-shrink: 0;
}

.text {
  color: #333;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.retry-btn {
  width: 24px;
  height: 24px;
  border: none;
  border-radius: 50%;
  background: rgba(0, 0, 0, 0.1);
  color: #666;
  cursor: pointer;
  font-size: 0.8rem;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  transition: all 0.2s;
}

.retry-btn:hover {
  background: rgba(0, 0, 0, 0.2);
}

.play-button {
  width: 40px;
  height: 40px;
  border: none;
  border-radius: 50%;
  background: #f5f5f5;
  color: #666;
  cursor: pointer;
  font-size: 1rem;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.3s;
}

.play-button:hover {
  background: #e8eaf6;
  color: #667eea;
}
</style>
