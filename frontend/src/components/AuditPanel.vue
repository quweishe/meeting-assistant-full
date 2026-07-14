<template>
  <el-card class="audit-panel" shadow="never">
    <div class="audit-header">
      <span>🔒 安全审计</span>
      <el-tag v-if="auditResult" :type="riskType[auditResult.risk_level]">
        {{ auditResult.is_compliant ? '合规' : '需关注' }}
      </el-tag>
    </div>

    <div v-if="!auditResult" class="audit-placeholder">
      <el-button @click="runAudit">
        <el-icon><Search /></el-icon> 开始审计
      </el-button>
    </div>

    <div v-else>
      <div class="risk-level">
        <span>风险等级：</span>
        <el-tag :type="riskType[auditResult.risk_level]" size="large">
          {{ riskLevelMap[auditResult.risk_level] }}
        </el-tag>
      </div>

      <div v-if="auditResult.violations.length" class="violations">
        <div class="violation-title">⚠️ 发现敏感内容</div>
        <div v-for="(v, i) in auditResult.violations" :key="i" class="violation-item">
          <el-tag :type="v.level === 'high' ? 'danger' : 'warning'" size="small">{{ v.word }}</el-tag>
          <span class="context">{{ v.context }}</span>
        </div>
      </div>

      <div class="suggestion">
        <el-icon><InfoFilled /></el-icon>
        <span>{{ auditResult.suggestion }}</span>
      </div>

      <el-button size="small" text @click="runAudit">重新审计</el-button>
    </div>
  </el-card>
</template>

<script setup>
import { ref } from 'vue'
import { ElMessage } from 'element-plus'
import { Search, InfoFilled } from '@element-plus/icons-vue'
import { auditContent } from '@/api/meeting'

const props = defineProps({
  transcript: { type: String, default: '' }
})

const auditResult = ref(null)

const riskType = { low: 'success', medium: 'warning', high: 'danger' }
const riskLevelMap = { low: '低风险', medium: '中风险', high: '高风险' }

const runAudit = async () => {
  if (!props.transcript) {
    ElMessage.warning('暂无会议内容')
    return
  }

  try {
    const res = await auditContent({ text: props.transcript })
    if (res.success) {
      auditResult.value = res
      ElMessage.success('审计完成')
    } else {
      ElMessage.error('审计失败：' + (res.message || '未知错误'))
    }
  } catch (error) {
    ElMessage.error('审计失败')
  }
}
</script>

<style scoped>
.audit-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
  font-size: 16px;
  font-weight: 500;
}

.audit-placeholder {
  text-align: center;
  padding: 24px;
}

.risk-level {
  margin-bottom: 16px;
  display: flex;
  align-items: center;
  gap: 12px;
}

.violations {
  background: #fef0e6;
  padding: 12px;
  border-radius: 8px;
  margin-bottom: 16px;
}

.violation-title {
  font-weight: 500;
  margin-bottom: 8px;
}

.violation-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 8px 0;
  border-bottom: 1px solid #f5d5b3;
}

.violation-item:last-child {
  border-bottom: none;
}

.context {
  font-size: 13px;
  color: #666;
  flex: 1;
}

.suggestion {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 12px;
  background: #e6f2ff;
  border-radius: 8px;
  font-size: 13px;
  margin-bottom: 12px;
}
</style>
