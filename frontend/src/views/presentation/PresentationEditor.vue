<template>
  <div class="presentation-editor">
    <div class="page-header">
      <h2>{{ isEdit ? '编辑课件' : '创建课件' }}</h2>
      <div class="header-actions">
        <el-button @click="router.back()">取消</el-button>
        <el-button type="primary" :loading="saving" @click="handleSave">
          保存
        </el-button>
      </div>
    </div>

    <el-row :gutter="24">
      <!-- 左侧：课件信息表单 -->
      <el-col :span="14">
        <el-card shadow="never" class="form-card">
          <el-form
            ref="formRef"
            :model="form"
            :rules="rules"
            label-width="80px"
          >
            <el-form-item label="课件标题" prop="title">
              <el-input v-model="form.title" placeholder="请输入课件标题" maxlength="100" show-word-limit />
            </el-form-item>

            <el-form-item label="课件描述" prop="description">
              <el-input
                v-model="form.description"
                type="textarea"
                placeholder="请输入课件描述（可选）"
                :rows="3"
                maxlength="500"
                show-word-limit
              />
            </el-form-item>

            <el-row :gutter="16">
              <el-col :span="12">
                <el-form-item label="年级" prop="grade">
                  <el-select v-model="form.grade" placeholder="请选择年级" clearable style="width: 100%;">
                    <el-option label="一年级" value="一年级" />
                    <el-option label="二年级" value="二年级" />
                    <el-option label="三年级" value="三年级" />
                    <el-option label="四年级" value="四年级" />
                    <el-option label="五年级" value="五年级" />
                    <el-option label="六年级" value="六年级" />
                    <el-option label="七年级" value="七年级" />
                    <el-option label="八年级" value="八年级" />
                    <el-option label="九年级" value="九年级" />
                    <el-option label="高一" value="高一" />
                    <el-option label="高二" value="高二" />
                    <el-option label="高三" value="高三" />
                  </el-select>
                </el-form-item>
              </el-col>
              <el-col :span="12">
                <el-form-item label="科目" prop="subject">
                  <el-select v-model="form.subject" placeholder="请选择科目" clearable style="width: 100%;">
                    <el-option label="语文" value="语文" />
                    <el-option label="数学" value="数学" />
                    <el-option label="英语" value="英语" />
                    <el-option label="物理" value="物理" />
                    <el-option label="化学" value="化学" />
                    <el-option label="生物" value="生物" />
                    <el-option label="历史" value="历史" />
                    <el-option label="地理" value="地理" />
                    <el-option label="政治" value="政治" />
                    <el-option label="其他" value="其他" />
                  </el-select>
                </el-form-item>
              </el-col>
            </el-row>

            <el-form-item label="公开课件">
              <el-switch
                v-model="form.is_public"
                active-text="公开"
                inactive-text="私有"
              />
              <span class="form-tip">公开课件可被其他教师浏览和使用</span>
            </el-form-item>
          </el-form>
        </el-card>
      </el-col>

      <!-- 右侧：文件上传 -->
      <el-col :span="10">
        <el-card shadow="never" class="upload-card">
          <template #header>
            <span>课件文件</span>
          </template>

          <el-upload
            class="upload-area"
            drag
            action="#"
            :auto-upload="false"
            :limit="1"
            accept=".pptx,.ppt,.pdf"
            :on-change="handleFileChange"
            :on-remove="handleFileRemove"
          >
            <el-icon :size="48" color="#c0c4cc"><UploadFilled /></el-icon>
            <div class="upload-text">
              将文件拖到此处，或 <em>点击上传</em>
            </div>
            <template #tip>
              <div class="upload-tip">
                支持 .pptx、.ppt、.pdf 格式，文件大小不超过 100MB
              </div>
            </template>
          </el-upload>

          <div v-if="form.file" class="file-info">
            <el-icon color="#67c23a"><CircleCheckFilled /></el-icon>
            <span>{{ form.file.name }}</span>
          </div>
        </el-card>

        <!-- 预览按钮 -->
        <el-card shadow="never" class="preview-card">
          <template #header>
            <span>操作</span>
          </template>
          <el-button
            type="success"
            style="width: 100%;"
            :disabled="!presentationId"
            @click="handlePreview"
          >
            <el-icon><View /></el-icon>
            预览课件
          </el-button>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage, type FormInstance, type FormRules, type UploadFile } from 'element-plus'
import { UploadFilled, CircleCheckFilled, View } from '@element-plus/icons-vue'
import { usePresentationStore } from '@/stores/modules/presentation'

const route = useRoute()
const router = useRouter()
const presentationStore = usePresentationStore()

const presentationId = computed(() => (route.params.id ? Number(route.params.id) : null))
const isEdit = computed(() => !!presentationId.value)

const formRef = ref<FormInstance>()
const saving = ref(false)

const form = reactive({
  title: '',
  description: '',
  grade: '',
  subject: '',
  is_public: false,
  file: null as File | null,
})

const rules: FormRules = {
  title: [
    { required: true, message: '请输入课件标题', trigger: 'blur' },
    { min: 2, max: 100, message: '标题长度 2-100 个字符', trigger: 'blur' },
  ],
}

function handleFileChange(file: UploadFile) {
  if (file.raw) {
    form.file = file.raw
  }
}

function handleFileRemove() {
  form.file = null
}

async function handleSave() {
  const valid = await formRef.value?.validate().catch(() => false)
  if (!valid) return

  saving.value = true
  try {
    await presentationStore.createPresentation({
      title: form.title,
      description: form.description || undefined,
      grade: form.grade || undefined,
      subject: form.subject || undefined,
      is_public: form.is_public,
      file: form.file || undefined,
    })
    ElMessage.success('保存成功')
    router.push('/presentations')
  } catch {
    // 错误已在拦截器中处理
  } finally {
    saving.value = false
  }
}

function handlePreview() {
  if (presentationId.value) {
    router.push(`/presentations/${presentationId.value}/present`)
  }
}

onMounted(async () => {
  if (isEdit.value && presentationId.value) {
    await presentationStore.setCurrentPresentation(presentationId.value)
    const p = presentationStore.currentPresentation
    if (p) {
      form.title = p.title
      form.description = p.description || ''
      form.grade = p.grade || ''
      form.subject = p.subject || ''
      form.is_public = p.is_public
    }
  }
})
</script>

<style scoped>
.presentation-editor {
  padding: 24px;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.page-header h2 {
  font-size: 22px;
  font-weight: 600;
  color: #303133;
  margin: 0;
}

.header-actions {
  display: flex;
  gap: 8px;
}

.form-card {
  margin-bottom: 20px;
}

.form-tip {
  margin-left: 12px;
  font-size: 12px;
  color: #909399;
}

.upload-card {
  margin-bottom: 16px;
}

.upload-area {
  width: 100%;
}

.upload-area :deep(.el-upload-dragger) {
  width: 100%;
}

.upload-text {
  font-size: 14px;
  color: #606266;
  margin-top: 8px;
}

.upload-text em {
  color: #409eff;
  font-style: normal;
}

.upload-tip {
  font-size: 12px;
  color: #909399;
  margin-top: 8px;
}

.file-info {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-top: 12px;
  font-size: 14px;
  color: #606266;
}

.preview-card {
  margin-bottom: 20px;
}
</style>
