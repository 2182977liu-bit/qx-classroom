<template>
  <div class="room-create">
    <div class="page-header">
      <h2>创建教室</h2>
    </div>

    <el-card shadow="never" class="form-card">
      <el-form
        ref="formRef"
        :model="form"
        :rules="rules"
        label-width="100px"
        label-position="right"
        style="max-width: 500px;"
      >
        <el-form-item label="教室名称" prop="title">
          <el-input v-model="form.title" placeholder="请输入教室名称" maxlength="50" show-word-limit />
        </el-form-item>

        <el-form-item label="科目" prop="subject">
          <el-input v-model="form.subject" placeholder="请输入科目（可选）" maxlength="30" />
        </el-form-item>

        <el-form-item label="最大学生数" prop="max_students">
          <el-input-number
            v-model="form.max_students"
            :min="1"
            :max="500"
            :step="10"
          />
        </el-form-item>

        <el-form-item>
          <el-button type="primary" :loading="creating" @click="handleCreate">
            创建教室
          </el-button>
          <el-button @click="router.back()">取消</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 创建成功弹窗 -->
    <el-dialog
      v-model="showResult"
      title="教室创建成功"
      width="420px"
      :close-on-click-modal="false"
    >
      <div class="result-content">
        <el-result icon="success" title="教室创建成功" sub-title="请将教室代码分享给学生">
          <template #extra>
            <div class="room-code-section">
              <p class="code-label">教室代码</p>
              <div class="code-value">
                <span>{{ createdRoom?.room_code }}</span>
                <el-button text type="primary" @click="copyCode">
                  <el-icon><CopyDocument /></el-icon>
                  复制
                </el-button>
              </div>
            </div>

            <QrCode :value="joinUrl" :size="180" class="qr-section" />

            <div class="result-actions">
              <el-button type="primary" @click="enterRoom">
                立即进入教室
              </el-button>
              <el-button @click="showResult = false">
                返回列表
              </el-button>
            </div>
          </template>
        </el-result>
      </div>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, type FormInstance, type FormRules } from 'element-plus'
import { CopyDocument } from '@element-plus/icons-vue'
import { useRoomStore } from '@/stores/modules/room'
import QrCode from '@/components/business/QrCode.vue'

const router = useRouter()
const roomStore = useRoomStore()

const formRef = ref<FormInstance>()
const creating = ref(false)
const showResult = ref(false)

const form = reactive({
  title: '',
  subject: '',
  max_students: 50,
})

const rules: FormRules = {
  title: [
    { required: true, message: '请输入教室名称', trigger: 'blur' },
    { min: 2, max: 50, message: '名称长度 2-50 个字符', trigger: 'blur' },
  ],
}

const joinUrl = computed(() => {
  if (!createdRoom.value) return ''
  return `${window.location.origin}/join?code=${createdRoom.value.room_code}`
})

async function handleCreate() {
  const valid = await formRef.value?.validate().catch(() => false)
  if (!valid) return

  creating.value = true
  try {
    const room = await roomStore.createRoom({
      title: form.title,
      subject: form.subject || undefined,
      max_students: form.max_students,
    })
    createdRoom.value = room
    showResult.value = true
    ElMessage.success('教室创建成功')
  } catch {
    // 错误已在拦截器中处理
  } finally {
    creating.value = false
  }
}

function copyCode() {
  if (!createdRoom.value) return
  navigator.clipboard.writeText(createdRoom.value.room_code).then(() => {
    ElMessage.success('教室代码已复制到剪贴板')
  })
}

function enterRoom() {
  if (!createdRoom.value) return
  showResult.value = false
  router.push(`/rooms/${createdRoom.value.id}`)
}
</script>

<style scoped>
.room-create {
  padding: 24px;
}

.page-header {
  margin-bottom: 20px;
}

.page-header h2 {
  font-size: 22px;
  font-weight: 600;
  color: #303133;
  margin: 0;
}

.form-card {
  margin-bottom: 20px;
}

.room-code-section {
  text-align: center;
  margin-bottom: 20px;
}

.code-label {
  font-size: 14px;
  color: #909399;
  margin-bottom: 8px;
}

.code-value {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 12px;
  font-size: 32px;
  font-weight: 700;
  color: #409eff;
  letter-spacing: 4px;
}

.qr-section {
  display: flex;
  justify-content: center;
  margin-bottom: 20px;
}

.result-actions {
  display: flex;
  justify-content: center;
  gap: 12px;
}
</style>
