<template>
  <div class="task-manager">
    <div class="modal-overlay" @click="closeModal">
      <div class="task-modal" @click.stop>
        <div class="modal-header">
          <h3>⏰ 定时任务管理</h3>
          <button class="modal-close-btn" @click="closeModal">×</button>
        </div>
        
        <div class="modal-content">
          <div class="stats-bar">
            <div class="stat-item">
              <span class="stat-icon">📊</span>
              <span class="stat-value">{{ tasks.length }}</span>
              <span class="stat-label">总任务</span>
            </div>
            <div class="stat-item active">
              <span class="stat-icon">▶️</span>
              <span class="stat-value">{{ activeCount }}</span>
              <span class="stat-label">进行中</span>
            </div>
            <div class="stat-item completed">
              <span class="stat-icon">✅</span>
              <span class="stat-value">{{ completedCount }}</span>
              <span class="stat-label">已完成</span>
            </div>
          </div>
          
          <button class="add-task-btn" @click="showCreateForm = !showCreateForm">
            + 新建任务
          </button>
          
          <div v-if="showCreateForm" class="create-form">
            <div class="form-group">
              <label>任务名称 *</label>
              <input
                type="text"
                v-model="newTask.name"
                placeholder="给任务起个名字"
              />
            </div>
            
            <div class="form-group">
              <label>描述</label>
              <input
                type="text"
                v-model="newTask.description"
                placeholder="任务的详细描述"
              />
            </div>
            
            <div class="form-group">
              <label>提醒内容 *</label>
              <textarea
                v-model="newTask.message"
                placeholder="要提醒的内容"
                rows="3"
              ></textarea>
            </div>
            
            <div class="form-row">
              <div class="form-group">
                <label>任务类型</label>
                <select v-model="newTask.task_type">
                  <option value="reminder">⏰ 提醒</option>
                  <option value="action">⚡ 执行动作</option>
                  <option value="report">📊 生成报告</option>
                </select>
              </div>
              
              <div class="form-group">
                <label>执行频率</label>
                <select v-model="newTask.frequency">
                  <option value="once">单次</option>
                  <option value="daily">每天</option>
                  <option value="weekly">每周</option>
                  <option value="monthly">每月</option>
                </select>
              </div>
            </div>
            
            <div class="form-row">
              <div class="form-group">
                <label>开始时间</label>
                <input
                  type="datetime-local"
                  v-model="newTask.start_time"
                />
              </div>
              
              <div class="form-group">
                <label>结束时间</label>
                <input
                  type="datetime-local"
                  v-model="newTask.end_time"
                />
              </div>
            </div>
            
            <div class="form-group">
              <label class="checkbox-label">
                <input
                  type="checkbox"
                  v-model="newTask.is_enabled"
                />
                <span>立即启用</span>
              </label>
            </div>
            
            <div class="form-actions">
              <button class="cancel-btn" @click="cancelCreate">取消</button>
              <button class="save-btn" @click="createTask">创建任务</button>
            </div>
          </div>
          
          <div class="tasks-list">
            <div v-if="tasks.length === 0" class="empty-state">
              <span class="empty-icon">📅</span>
              <p>还没有定时任务</p>
              <p class="hint">点击上方按钮创建一个新任务</p>
            </div>
            
            <div
              v-for="task in tasks"
              :key="task.id"
              :class="['task-item', { disabled: !task.is_enabled }]"
            >
              <div class="task-status">
                <button
                  :class="['toggle-btn', { active: task.is_enabled }]"
                  @click="toggleTask(task)"
                  :title="task.is_enabled ? '暂停任务' : '启用任务'"
                >
                  {{ task.is_enabled ? '▶️' : '⏸️' }}
                </button>
              </div>
              
              <div class="task-content">
                <div class="task-header">
                  <span class="task-name">{{ task.name }}</span>
                  <span :class="['task-type-badge', task.task_type]">
                    {{ getTaskTypeLabel(task.task_type) }}
                  </span>
                </div>
                <div v-if="task.description" class="task-description">
                  {{ task.description }}
                </div>
                <div class="task-meta">
                  <span class="meta-item">
                    🔄 {{ getFrequencyLabel(task.frequency) }}
                  </span>
                  <span v-if="task.next_run" class="meta-item">
                    ⏰ {{ formatDateTime(task.next_run) }}
                  </span>
                  <span class="meta-item">
                    已执行 {{ task.run_count }} 次
                  </span>
                </div>
                <div v-if="task.last_error" class="task-error">
                  ⚠️ {{ task.last_error }}
                </div>
              </div>
              
              <div class="task-actions">
                <button @click="runNow(task)" title="立即执行">▶️</button>
                <button @click="editTask(task)" title="编辑">✏️</button>
                <button @click="deleteTask(task.id)" title="删除">🗑️</button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
    
    <div v-if="showEditForm" class="modal-overlay" @click="closeEditForm">
      <div class="edit-modal" @click.stop>
        <div class="modal-header">
          <h3>✏️ 编辑任务</h3>
          <button class="modal-close-btn" @click="closeEditForm">×</button>
        </div>
        <div class="modal-content">
          <div class="form-group">
            <label>任务名称</label>
            <input type="text" v-model="editingTask.name" />
          </div>
          <div class="form-group">
            <label>描述</label>
            <input type="text" v-model="editingTask.description" />
          </div>
          <div class="form-group">
            <label>提醒内容</label>
            <textarea v-model="editingTask.message" rows="3"></textarea>
          </div>
          <div class="form-group">
            <label>执行频率</label>
            <select v-model="editingTask.frequency">
              <option value="once">单次</option>
              <option value="daily">每天</option>
              <option value="weekly">每周</option>
              <option value="monthly">每月</option>
            </select>
          </div>
          <div class="form-actions">
            <button class="cancel-btn" @click="closeEditForm">取消</button>
            <button class="save-btn" @click="saveEdit">保存</button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  name: 'TaskManager',
  
  emits: ['close'],
  
  data() {
    return {
      tasks: [],
      showCreateForm: false,
      showEditForm: false,
      editingTask: null,
      newTask: {
        name: '',
        description: '',
        message: '',
        task_type: 'reminder',
        frequency: 'once',
        start_time: '',
        end_time: '',
        is_enabled: true
      }
    }
  },
  
  computed: {
    activeCount() {
      return this.tasks.filter(t => t.is_enabled).length
    },
    completedCount() {
      return this.tasks.filter(t => t.status === 'completed').length
    }
  },
  
  mounted() {
    this.loadTasks()
  },
  
  methods: {
    async loadTasks() {
      try {
        const response = await fetch('http://127.0.0.1:8000/api/tasks/')
        const data = await response.json()
        this.tasks = data.tasks || []
      } catch (error) {
        console.error('加载任务失败:', error)
      }
    },
    
    async createTask() {
      if (!this.newTask.name || !this.newTask.message) {
        alert('请填写任务名称和提醒内容')
        return
      }
      
      try {
        const response = await fetch('http://127.0.0.1:8000/api/tasks/', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(this.newTask)
        })
        
        const data = await response.json()
        if (data.success) {
          this.tasks.unshift(data.task)
          this.cancelCreate()
        }
      } catch (error) {
        console.error('创建任务失败:', error)
        alert('创建任务失败')
      }
    },
    
    cancelCreate() {
      this.showCreateForm = false
      this.newTask = {
        name: '',
        description: '',
        message: '',
        task_type: 'reminder',
        frequency: 'once',
        start_time: '',
        end_time: '',
        is_enabled: true
      }
    },
    
    async toggleTask(task) {
      try {
        const response = await fetch(`http://127.0.0.1:8000/api/tasks/${task.id}/toggle`, {
          method: 'POST'
        })
        const data = await response.json()
        if (data.success) {
          task.is_enabled = data.is_enabled
        }
      } catch (error) {
        console.error('切换任务状态失败:', error)
      }
    },
    
    async runNow(task) {
      try {
        const response = await fetch(`http://127.0.0.1:8000/api/tasks/${task.id}/run`, {
          method: 'POST'
        })
        const data = await response.json()
        if (data.success) {
          alert('任务已执行')
          this.loadTasks()
        }
      } catch (error) {
        console.error('执行任务失败:', error)
      }
    },
    
    editTask(task) {
      this.editingTask = { ...task }
      this.showEditForm = true
    },
    
    closeEditForm() {
      this.showEditForm = false
      this.editingTask = null
    },
    
    async saveEdit() {
      if (!this.editingTask) return
      
      try {
        const response = await fetch(
          `http://127.0.0.1:8000/api/tasks/${this.editingTask.id}`,
          {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
              name: this.editingTask.name,
              description: this.editingTask.description,
              message: this.editingTask.message,
              frequency: this.editingTask.frequency
            })
          }
        )
        const data = await response.json()
        if (data.success) {
          this.closeEditForm()
          this.loadTasks()
        }
      } catch (error) {
        console.error('保存任务失败:', error)
      }
    },
    
    async deleteTask(taskId) {
      if (!confirm('确定要删除这个任务吗？')) return
      
      try {
        const response = await fetch(`http://127.0.0.1:8000/api/tasks/${taskId}`, {
          method: 'DELETE'
        })
        const data = await response.json()
        if (data.success) {
          this.tasks = this.tasks.filter(t => t.id !== taskId)
        }
      } catch (error) {
        console.error('删除任务失败:', error)
      }
    },
    
    getTaskTypeLabel(type) {
      const labels = {
        reminder: '提醒',
        action: '动作',
        report: '报告'
      }
      return labels[type] || type
    },
    
    getFrequencyLabel(frequency) {
      const labels = {
        once: '单次',
        daily: '每天',
        weekly: '每周',
        monthly: '每月'
      }
      return labels[frequency] || frequency
    },
    
    formatDateTime(dt) {
      if (!dt) return ''
      const date = new Date(dt)
      return date.toLocaleString('zh-CN')
    },
    
    closeModal() {
      this.$emit('close')
    }
  }
}
</script>

<style scoped>
.task-modal {
  background: white;
  border-radius: 20px;
  width: 90%;
  max-width: 800px;
  max-height: 85vh;
  display: flex;
  flex-direction: column;
  box-shadow: 0 25px 80px rgba(0, 0, 0, 0.25);
  animation: modalSlideIn 0.4s cubic-bezier(0.4, 0, 0.2, 1);
}

.edit-modal {
  background: white;
  border-radius: 16px;
  width: 90%;
  max-width: 500px;
  padding: 24px;
  box-shadow: 0 25px 80px rgba(0, 0, 0, 0.25);
}

.modal-header {
  padding: 20px 24px;
  border-bottom: 1px solid #eee;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.modal-header h3 {
  font-size: 1.2rem;
  color: #333;
  font-weight: 600;
}

.modal-close-btn {
  width: 32px;
  height: 32px;
  background: #f5f5f5;
  border: none;
  border-radius: 8px;
  cursor: pointer;
  font-size: 1.2rem;
  color: #999;
}

.modal-content {
  padding: 20px 24px;
  overflow-y: auto;
  flex: 1;
}

.stats-bar {
  display: flex;
  gap: 16px;
  margin-bottom: 20px;
}

.stat-item {
  flex: 1;
  padding: 16px;
  background: #f5f5f5;
  border-radius: 12px;
  text-align: center;
}

.stat-item.active {
  background: #e8f5e9;
}

.stat-item.completed {
  background: #e3f2fd;
}

.stat-icon {
  display: block;
  font-size: 1.5rem;
  margin-bottom: 4px;
}

.stat-value {
  display: block;
  font-size: 1.5rem;
  font-weight: 600;
  color: #333;
}

.stat-label {
  display: block;
  font-size: 0.8rem;
  color: #666;
}

.add-task-btn {
  width: 100%;
  padding: 14px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border: none;
  border-radius: 12px;
  cursor: pointer;
  font-size: 0.95rem;
  font-weight: 500;
  margin-bottom: 16px;
}

.create-form {
  background: #fafafa;
  padding: 20px;
  border-radius: 12px;
  margin-bottom: 16px;
}

.form-group {
  margin-bottom: 16px;
}

.form-group label {
  display: block;
  margin-bottom: 8px;
  font-size: 0.85rem;
  color: #333;
  font-weight: 500;
}

.form-group input,
.form-group textarea,
.form-group select {
  width: 100%;
  padding: 10px 14px;
  border: 2px solid #e0e0e0;
  border-radius: 8px;
  font-size: 0.9rem;
}

.form-group input:focus,
.form-group textarea:focus,
.form-group select:focus {
  outline: none;
  border-color: #667eea;
}

.form-row {
  display: flex;
  gap: 16px;
}

.form-row .form-group {
  flex: 1;
}

.checkbox-label {
  display: flex;
  align-items: center;
  gap: 8px;
  cursor: pointer;
}

.checkbox-label input {
  width: auto;
}

.form-actions {
  display: flex;
  gap: 12px;
  justify-content: flex-end;
}

.cancel-btn {
  padding: 10px 20px;
  background: #f5f5f5;
  color: #666;
  border: none;
  border-radius: 8px;
  cursor: pointer;
}

.save-btn {
  padding: 10px 20px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border: none;
  border-radius: 8px;
  cursor: pointer;
}

.tasks-list {
  max-height: 400px;
  overflow-y: auto;
}

.task-item {
  display: flex;
  align-items: flex-start;
  gap: 12px;
  padding: 16px;
  background: #fafafa;
  border-radius: 12px;
  margin-bottom: 12px;
  transition: all 0.3s;
}

.task-item:hover {
  background: #f0f0ff;
}

.task-item.disabled {
  opacity: 0.6;
}

.toggle-btn {
  width: 36px;
  height: 36px;
  background: #e0e0e0;
  border: none;
  border-radius: 8px;
  cursor: pointer;
  font-size: 1rem;
}

.toggle-btn.active {
  background: #4caf50;
  color: white;
}

.task-content {
  flex: 1;
}

.task-header {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 8px;
}

.task-name {
  font-weight: 600;
  color: #333;
}

.task-type-badge {
  padding: 2px 8px;
  border-radius: 4px;
  font-size: 0.75rem;
  background: #e3f2fd;
  color: #1976d2;
}

.task-type-badge.reminder {
  background: #fff3e0;
  color: #e65100;
}

.task-type-badge.action {
  background: #e8f5e9;
  color: #388e3c;
}

.task-description {
  font-size: 0.85rem;
  color: #666;
  margin-bottom: 8px;
}

.task-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  font-size: 0.8rem;
  color: #999;
}

.task-error {
  margin-top: 8px;
  padding: 8px;
  background: #ffebee;
  border-radius: 6px;
  font-size: 0.8rem;
  color: #c62828;
}

.task-actions {
  display: flex;
  gap: 8px;
}

.task-actions button {
  width: 32px;
  height: 32px;
  background: #f5f5f5;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  font-size: 0.9rem;
  transition: all 0.2s;
}

.task-actions button:hover {
  background: #e8eaf6;
}

.empty-state {
  text-align: center;
  padding: 40px 20px;
}

.empty-icon {
  font-size: 3rem;
  display: block;
  margin-bottom: 12px;
}

.empty-state p {
  color: #666;
  margin: 4px 0;
}

.empty-state .hint {
  font-size: 0.85rem;
  color: #999;
}

@keyframes modalSlideIn {
  from {
    opacity: 0;
    transform: translateY(20px) scale(0.95);
  }
  to {
    opacity: 1;
    transform: translateY(0) scale(1);
  }
}
</style>
