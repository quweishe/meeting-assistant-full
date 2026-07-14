<template>
  <Layout />
</template>

<script setup>
import Layout from '@/components/Layout.vue'
</script>

<style>
/* ========== 全局主题样式 ========== */

/* 暗色模式基础样式 */
.dark {
  background: linear-gradient(135deg, #0f0f12 0%, #1a1a2e 50%, #16213e 100%);
  color: #e2e8f0;
}

.dark * {
  color-scheme: dark;
}

/* 暗色模式文本颜色 - 确保所有文本清晰可见 */
.dark p,
.dark span,
.dark div,
.dark li,
.dark a,
.dark h1,
.dark h2,
.dark h3,
.dark h4,
.dark h5,
.dark h6 {
  color: #e2e8f0 !important;
}

/* 暗色模式卡片内容文本 */
.dark .el-card__body,
.dark .el-card__header {
  color: #e2e8f0 !important;
}

/* 亮色模式基础样式 - 清新蓝绿渐变 */
.light {
  background: linear-gradient(180deg, #ffffff 0%, #f0f9ff 20%, #e0f2fe 40%, #ecfdf5 60%, #faf5ff 80%, #ffffff 100%);
  color: #0f172a;
}

.light * {
  color-scheme: light;
}

/* ========== 布局组件样式 ========== */

/* 布局容器 - 暗色模式 */
.dark .layout {
  background: linear-gradient(135deg, #0f0f12 0%, #1a1a2e 50%, #16213e 100%);
}

/* 布局容器 - 亮色模式 */
.light .layout {
  background: linear-gradient(180deg, #ffffff 0%, #f0f9ff 20%, #e0f2fe 40%, #ecfdf5 60%, #faf5ff 80%, #ffffff 100%);
}

/* 侧边栏 - 暗色模式 */
.dark .sidebar {
  background: rgba(26, 26, 46, 0.9);
  backdrop-filter: blur(20px);
  border-right: 1px solid rgba(168, 85, 247, 0.2);
}

/* 侧边栏 - 亮色模式 */
.light .sidebar {
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(20px);
  border-right: 1px solid rgba(59, 130, 246, 0.12);
  box-shadow: 4px 0 30px rgba(59, 130, 246, 0.06), 0 0 60px rgba(16, 185, 129, 0.04), inset 0 1px 0 rgba(255, 255, 255, 0.8);
}

/* Logo - 暗色模式 */
.dark .logo {
  border-bottom: 1px solid rgba(168, 85, 247, 0.15);
}

/* Logo - 亮色模式 */
.light .logo {
  border-bottom: 1px solid rgba(59, 130, 246, 0.08);
}

/* Logo文字 - 亮色模式 */
.light .logo-text {
  background: linear-gradient(135deg, #1e40af 0%, #3b82f6 30%, #06b6d4 60%, #10b981 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  text-shadow: 0 0 30px rgba(59, 130, 246, 0.3);
}

/* 导航项 - 暗色模式 */
.dark .nav-item {
  color: #94a3b8;
}

.dark .nav-item::before {
  background: linear-gradient(180deg, #a855f7 0%, #ec4899 50%, #06b6d4 100%);
}

.dark .nav-item:hover {
  color: #e2e8f0;
  background: rgba(168, 85, 247, 0.1);
}

.dark .nav-item.active {
  color: #e2e8f0;
  background: rgba(168, 85, 247, 0.15);
}

.dark .nav-item.active .nav-icon {
  color: #a855f7;
}

.dark .nav-glow {
  background: linear-gradient(135deg, rgba(168, 85, 247, 0.3) 0%, rgba(236, 72, 153, 0.3) 100%);
}

/* 导航项 - 亮色模式 */
.light .nav-item {
  color: #475569;
}

.light .nav-item::before {
  background: linear-gradient(180deg, #1e40af 0%, #3b82f6 40%, #06b6d4 80%, #10b981 100%);
}

.light .nav-item:hover {
  color: #1e40af;
  background: linear-gradient(135deg, rgba(59, 130, 246, 0.08) 0%, rgba(6, 182, 212, 0.06) 100%);
  box-shadow: inset 0 0 20px rgba(59, 130, 246, 0.05), 0 4px 12px rgba(59, 130, 246, 0.08);
}

.light .nav-item.active {
  color: #1e40af;
  background: linear-gradient(135deg, rgba(59, 130, 246, 0.15) 0%, rgba(6, 182, 212, 0.1) 100%);
  box-shadow: inset 0 0 30px rgba(59, 130, 246, 0.1), 0 0 20px rgba(59, 130, 246, 0.12);
}

.light .nav-item.active .nav-icon {
  color: #3b82f6;
  filter: drop-shadow(0 0 8px rgba(59, 130, 246, 0.4));
}

.light .nav-glow {
  background: linear-gradient(135deg, rgba(59, 130, 246, 0.25) 0%, rgba(6, 182, 212, 0.2) 50%, rgba(16, 185, 129, 0.15) 100%);
}

/* 侧边栏底部 - 暗色模式 */
.dark .sidebar-footer {
  border-top: 1px solid rgba(168, 85, 247, 0.15);
}

.dark .collapse-btn {
  color: #94a3b8;
  border-color: rgba(168, 85, 247, 0.3);
}

.dark .collapse-btn:hover {
  color: #e2e8f0;
  background: rgba(168, 85, 247, 0.2);
  border-color: rgba(168, 85, 247, 0.5);
}

/* 侧边栏底部 - 亮色模式 */
.light .sidebar-footer {
  border-top: 1px solid rgba(59, 130, 246, 0.1);
}

.light .collapse-btn {
  color: #64748b;
  border-color: rgba(59, 130, 246, 0.2);
}

.light .collapse-btn:hover {
  color: #1e40af;
  background: rgba(59, 130, 246, 0.15);
  border-color: rgba(59, 130, 246, 0.4);
}

/* 主内容区 - 暗色模式 */
.dark .main {
  background: transparent;
}

/* 主内容区 - 亮色模式 */
.light .main {
  background: transparent;
}

/* 顶部栏 - 暗色模式 */
.dark .header {
  background: rgba(26, 26, 46, 0.8);
  backdrop-filter: blur(20px);
  border-bottom: 1px solid rgba(168, 85, 247, 0.2);
}

.dark .page-title {
  background: linear-gradient(135deg, #a855f7 0%, #ec4899 50%, #06b6d4 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

/* 顶部栏 - 亮色模式 */
.light .header {
  background: rgba(255, 255, 255, 0.92);
  backdrop-filter: blur(24px);
  border-bottom: 1px solid rgba(59, 130, 246, 0.08);
  box-shadow: 0 4px 20px rgba(59, 130, 246, 0.05), inset 0 1px 0 rgba(255, 255, 255, 0.9);
}

.light .page-title {
  background: linear-gradient(135deg, #1e40af 0%, #3b82f6 35%, #06b6d4 70%, #10b981 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

/* ========== Element Plus 组件样式覆盖 ========== */

/* 输入框 - 暗色模式 */
.dark .el-input__wrapper,
.dark .el-textarea__inner,
.dark .el-select__wrapper {
  background-color: rgba(30, 30, 46, 0.8) !important;
  box-shadow: 0 0 0 1px rgba(168, 85, 247, 0.3) !important;
}

.dark .el-input__inner,
.dark .el-textarea__inner {
  color: #e2e8f0 !important;
}

/* 输入框 - 亮色模式 */
.light .el-input__wrapper,
.light .el-textarea__inner,
.light .el-select__wrapper {
  background-color: rgba(255, 255, 255, 0.95) !important;
  box-shadow: 0 0 0 1px rgba(59, 130, 246, 0.15) !important, 0 2px 8px rgba(59, 130, 246, 0.06) !important;
  border-radius: 12px !important;
}

.light .el-input__inner,
.light .el-textarea__inner {
  color: #1e293b !important;
}

.light .el-input__wrapper:hover,
.light .el-select__wrapper:hover {
  box-shadow: 0 0 0 1px rgba(59, 130, 246, 0.25) !important, 0 4px 16px rgba(59, 130, 246, 0.1) !important;
}

/* 对话框 - 暗色模式 */
.dark .el-dialog {
  background: rgba(26, 26, 46, 0.95) !important;
  backdrop-filter: blur(20px);
  border: 1px solid rgba(168, 85, 247, 0.2);
}

.dark .el-dialog__title {
  color: #e2e8f0 !important;
}

/* 对话框 - 亮色模式 */
.light .el-dialog {
  background: rgba(255, 255, 255, 0.98) !important;
  backdrop-filter: blur(24px);
  border: 1px solid rgba(59, 130, 246, 0.12);
  box-shadow: 0 20px 60px rgba(59, 130, 246, 0.1), 0 0 40px rgba(16, 185, 129, 0.05);
}

.light .el-dialog__title {
  color: #1e293b !important;
}

/* 表单标签 - 暗色模式 */
.dark .el-form-item__label {
  color: #94a3b8 !important;
}

.dark .el-form-item__label::before {
  color: rgba(168, 85, 247, 0.8) !important;
}

/* 表单标签 - 亮色模式 */
.light .el-form-item__label {
  color: #475569 !important;
}

.light .el-form-item__label::before {
  color: rgba(59, 130, 246, 0.8) !important;
}

/* 按钮 - 暗色模式 */
.dark .el-button {
  border-color: rgba(168, 85, 247, 0.3);
  color: #e2e8f0;
}

.dark .el-button:hover {
  border-color: rgba(168, 85, 247, 0.5);
  background: rgba(168, 85, 247, 0.1);
}

.dark .el-button--primary {
  background: linear-gradient(135deg, #a855f7 0%, #ec4899 100%);
  border-color: transparent;
}

.dark .el-button--primary:hover {
  background: linear-gradient(135deg, #c084fc 0%, #f472b6 100%);
}

/* 按钮 - 亮色模式 */
.light .el-button {
  border-color: rgba(59, 130, 246, 0.2);
  color: #475569;
  background: rgba(255, 255, 255, 0.8);
}

.light .el-button:hover {
  border-color: rgba(59, 130, 246, 0.4);
  background: rgba(59, 130, 246, 0.08);
  box-shadow: 0 4px 12px rgba(59, 130, 246, 0.08);
}

.light .el-button--primary {
  background: linear-gradient(135deg, #1e40af 0%, #3b82f6 40%, #06b6d4 80%, #10b981 100%);
  border-color: transparent;
  box-shadow: 0 4px 16px rgba(59, 130, 246, 0.35), 0 0 20px rgba(6, 182, 212, 0.2);
}

.light .el-button--primary:hover {
  background: linear-gradient(135deg, #3b82f6 0%, #60a5fa 30%, #22d3ee 60%, #34d399 100%);
  box-shadow: 0 6px 20px rgba(59, 130, 246, 0.4), 0 0 30px rgba(6, 182, 212, 0.25);
  transform: translateY(-1px);
}

/* 分页 - 暗色模式 */
.dark .el-pagination {
  color: #94a3b8;
}

.dark .el-pagination button,
.dark .el-pager li {
  background: rgba(30, 30, 46, 0.8);
  color: #94a3b8;
  border: 1px solid rgba(168, 85, 247, 0.2);
}

.dark .el-pagination button:hover,
.dark .el-pager li:hover {
  background: rgba(168, 85, 247, 0.2);
  color: #e2e8f0;
}

.dark .el-pager li.is-active {
  background: linear-gradient(135deg, #a855f7 0%, #ec4899 100%);
  color: white;
  border-color: transparent;
}

/* 分页 - 亮色模式 */
.light .el-pagination {
  color: #475569;
}

.light .el-pagination button,
.light .el-pager li {
  background: rgba(255, 255, 255, 0.95);
  color: #475569;
  border: 1px solid rgba(59, 130, 246, 0.15);
  border-radius: 8px;
}

.light .el-pagination button:hover,
.light .el-pager li:hover {
  background: linear-gradient(135deg, rgba(59, 130, 246, 0.12) 0%, rgba(6, 182, 212, 0.08) 100%);
  color: #1e40af;
  box-shadow: 0 2px 8px rgba(59, 130, 246, 0.1);
}

/* 卡片 - 暗色模式 */
.dark .el-card {
  background: rgba(30, 30, 46, 0.8) !important;
  border: 1px solid rgba(168, 85, 247, 0.2) !important;
}

.dark .el-card__header {
  border-bottom: 1px solid rgba(168, 85, 247, 0.15);
}

/* 卡片 - 亮色模式 */
.light .el-card {
  background: rgba(255, 255, 255, 0.98) !important;
  border: 1px solid rgba(59, 130, 246, 0.1) !important;
  box-shadow: 0 4px 16px rgba(59, 130, 246, 0.05), 0 1px 0 rgba(255, 255, 255, 0.8);
}

.light .el-card__header {
  border-bottom: 1px solid rgba(59, 130, 246, 0.08);
}

.light .el-pager li.is-active {
  background: linear-gradient(135deg, #1e40af 0%, #3b82f6 50%, #06b6d4 100%);
  color: white;
  border-color: transparent;
  box-shadow: 0 4px 12px rgba(59, 130, 246, 0.4);
}

/* ========== 历史记录页面样式 ========== */

/* 页面容器 - 暗色模式 */
.dark .history-view {
  background: transparent;
}

/* 页面容器 - 亮色模式 */
.light .history-view {
  background: transparent;
}

/* 页面头部 - 暗色模式 */
.dark .history-view .page-header {
  background: rgba(26, 26, 46, 0.9);
  backdrop-filter: blur(20px);
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.3);
  border: 1px solid rgba(168, 85, 247, 0.2);
}

.dark .history-view .page-header h2 {
  color: #e2e8f0;
}

.dark .history-view .header-subtitle {
  color: #94a3b8;
}

.dark .history-view .title-icon {
  background: linear-gradient(135deg, #a855f7 0%, #ec4899 100%);
  box-shadow: 0 4px 15px rgba(168, 85, 247, 0.4);
}

/* 页面头部 - 亮色模式 */
.light .history-view .page-header {
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(20px);
  box-shadow: 0 4px 15px rgba(0, 0, 0, 0.08);
  border: 1px solid rgba(59, 130, 246, 0.15);
}

.light .history-view .page-header h2 {
  color: #1e293b;
}

.light .history-view .header-subtitle {
  color: #64748b;
}

.light .history-view .title-icon {
  background: linear-gradient(135deg, #3b82f6 0%, #06b6d4 100%);
  box-shadow: 0 4px 15px rgba(59, 130, 246, 0.3);
}

/* 统计卡片 - 暗色模式 */
.dark .history-view .stat-card {
  background: rgba(26, 26, 46, 0.9);
  backdrop-filter: blur(20px);
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.3);
  border: 1px solid rgba(168, 85, 247, 0.2);
}

.dark .history-view .stat-icon {
  background: linear-gradient(135deg, rgba(168, 85, 247, 0.3) 0%, rgba(236, 72, 153, 0.3) 100%);
  color: #e2e8f0;
}

.dark .history-view .stat-value {
  color: #e2e8f0;
}

.dark .history-view .stat-label {
  color: #94a3b8;
}

/* 统计卡片 - 亮色模式 */
.light .history-view .stat-card {
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(20px);
  box-shadow: 0 4px 15px rgba(0, 0, 0, 0.08);
  border: 1px solid rgba(59, 130, 246, 0.15);
}

.light .history-view .stat-icon {
  background: linear-gradient(135deg, rgba(59, 130, 246, 0.2) 0%, rgba(6, 182, 212, 0.2) 100%);
  color: #1e40af;
}

.light .history-view .stat-value {
  color: #0f172a;
}

.light .history-view .stat-label {
  color: #64748b;
}

/* 历史卡片 - 暗色模式 */
.dark .history-view .history-card {
  background: rgba(26, 26, 46, 0.9);
  backdrop-filter: blur(20px);
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.3);
  border: 1px solid rgba(168, 85, 247, 0.2);
}

.dark .history-view .history-card:hover {
  box-shadow: 0 12px 32px rgba(0, 0, 0, 0.4), 0 0 40px rgba(168, 85, 247, 0.15);
  border-color: rgba(168, 85, 247, 0.4);
}

.dark .history-view .record-icon-wrapper {
  background: rgba(168, 85, 247, 0.2);
}

.dark .history-view .record-title {
  color: #e2e8f0;
}

.dark .history-view .meta-item {
  color: #94a3b8;
}

.dark .history-view .detail-btn {
  color: #94a3b8;
}

.dark .history-view .detail-btn:hover {
  color: #e2e8f0;
  background: rgba(168, 85, 247, 0.2);
}

.dark .history-view .delete-btn {
  color: #94a3b8;
}

.dark .history-view .delete-btn:hover {
  color: #ef4444;
  background: rgba(239, 68, 68, 0.2);
}

.dark .history-view .summary-preview {
  color: #cbd5e1;
}

.dark .history-view .keyword-tag {
  background: rgba(168, 85, 247, 0.2);
  color: #e2e8f0;
}

/* 历史卡片 - 亮色模式 */
.light .history-view .history-card {
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(20px);
  box-shadow: 0 4px 15px rgba(0, 0, 0, 0.08);
  border: 1px solid rgba(59, 130, 246, 0.15);
}

.light .history-view .history-card:hover {
  box-shadow: 0 12px 24px rgba(0, 0, 0, 0.12);
  border-color: rgba(59, 130, 246, 0.3);
}

.light .history-view .record-icon-wrapper {
  background: rgba(59, 130, 246, 0.1);
}

.light .history-view .record-title {
  color: #0f172a;
}

.light .history-view .meta-item {
  color: #64748b;
}

.light .history-view .detail-btn {
  color: #475569;
}

.light .history-view .detail-btn:hover {
  color: #1e40af;
  background: rgba(59, 130, 246, 0.1);
}

.light .history-view .delete-btn {
  color: #94a3b8;
}

.light .history-view .delete-btn:hover {
  color: #dc2626;
  background: rgba(220, 38, 38, 0.1);
}

.light .history-view .summary-preview {
  color: #334155;
}

.light .history-view .keyword-tag {
  background: rgba(59, 130, 246, 0.1);
  color: #475569;
}

/* 空状态 - 暗色模式 */
.dark .history-view .empty-state {
  background: rgba(26, 26, 46, 0.9);
  backdrop-filter: blur(20px);
  border: 1px solid rgba(168, 85, 247, 0.2);
}

/* 空状态 - 亮色模式 */
.light .history-view .empty-state {
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(20px);
  border: 1px solid rgba(59, 130, 246, 0.15);
}

/* 分页容器 - 暗色模式 */
.dark .history-view .pagination {
  background: rgba(26, 26, 46, 0.9);
  backdrop-filter: blur(20px);
  border: 1px solid rgba(168, 85, 247, 0.2);
}

/* 分页容器 - 亮色模式 */
.light .history-view .pagination {
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(20px);
  border: 1px solid rgba(59, 130, 246, 0.15);
}

/* 评分标签 - 暗色模式 */
.dark .history-view .score-excellent {
  background: rgba(168, 85, 247, 0.3);
  color: #e2e8f0;
}

.dark .history-view .score-good {
  background: rgba(59, 130, 246, 0.3);
  color: #e2e8f0;
}

.dark .history-view .score-normal {
  background: rgba(251, 191, 36, 0.3);
  color: #e2e8f0;
}

.dark .history-view .score-poor {
  background: rgba(239, 68, 68, 0.3);
  color: #e2e8f0;
}

/* 评分标签 - 亮色模式 */
.light .history-view .score-excellent {
  background: rgba(16, 185, 129, 0.15);
  color: #059669;
}

.light .history-view .score-good {
  background: rgba(37, 99, 235, 0.15);
  color: #2563eb;
}

.light .history-view .score-normal {
  background: rgba(217, 119, 6, 0.15);
  color: #d97706;
}

.light .history-view .score-poor {
  background: rgba(220, 38, 38, 0.15);
  color: #dc2626;
}

/* 详情弹窗 - 暗色模式 */
.dark .history-view .detail-dialog .el-dialog__header {
  border-bottom: 1px solid rgba(168, 85, 247, 0.2);
}

.dark .history-view .detail-header-info {
  background: rgba(168, 85, 247, 0.15);
  border: 1px solid rgba(168, 85, 247, 0.2);
}

.dark .history-view .meta-label {
  color: #94a3b8;
}

.dark .history-view .meta-value {
  color: #e2e8f0;
}

.dark .history-view .section-header h4 {
  color: #e2e8f0;
}

.dark .history-view .section-content {
  background: rgba(168, 85, 247, 0.15);
  border: 1px solid rgba(168, 85, 247, 0.2);
  color: #cbd5e1;
}

.dark .history-view .task-list {
  background: rgba(168, 85, 247, 0.15);
}

.dark .history-view .task-item {
  background: rgba(26, 26, 46, 0.9);
  border: 1px solid rgba(168, 85, 247, 0.2);
}

.dark .history-view .task-name {
  color: #e2e8f0;
}

.dark .history-view .task-assignee {
  color: #e2e8f0;
  background: rgba(168, 85, 247, 0.3);
}

.dark .history-view .decision-list {
  color: #cbd5e1;
}

.dark .history-view .transcript-content {
  background: rgba(168, 85, 247, 0.15);
  border: 1px solid rgba(168, 85, 247, 0.2);
  color: #cbd5e1;
}

.dark .history-view .transcript-content::-webkit-scrollbar-track {
  background: rgba(168, 85, 247, 0.2);
}

.dark .history-view .transcript-content::-webkit-scrollbar-thumb {
  background: rgba(168, 85, 247, 0.4);
}

.dark .history-view .copy-btn {
  background: linear-gradient(135deg, #a855f7 0%, #ec4899 100%);
}

.dark .history-view .cancel-btn {
  border-color: rgba(168, 85, 247, 0.3);
  color: #e2e8f0;
}

/* 详情弹窗 - 亮色模式 */
.light .history-view .detail-dialog .el-dialog__header {
  border-bottom: 1px solid rgba(59, 130, 246, 0.15);
}

.light .history-view .detail-header-info {
  background: rgba(59, 130, 246, 0.1);
  border: 1px solid rgba(59, 130, 246, 0.15);
}

.light .history-view .meta-label {
  color: #64748b;
}

.light .history-view .meta-value {
  color: #1e293b;
}

.light .history-view .section-header h4 {
  color: #0f172a;
}

.light .history-view .section-content {
  background: rgba(59, 130, 246, 0.08);
  border: 1px solid rgba(59, 130, 246, 0.15);
  color: #334155;
}

.light .history-view .task-list {
  background: rgba(59, 130, 246, 0.08);
}

.light .history-view .task-item {
  background: rgba(255, 255, 255, 0.95);
  border: 1px solid rgba(59, 130, 246, 0.15);
}

.light .history-view .task-name {
  color: #1e293b;
}

.light .history-view .task-assignee {
  color: #3b82f6;
  background: rgba(59, 130, 246, 0.15);
}

.light .history-view .decision-list {
  color: #334155;
}

.light .history-view .transcript-content {
  background: rgba(59, 130, 246, 0.08);
  border: 1px solid rgba(59, 130, 246, 0.15);
  color: #475569;
}

.light .history-view .copy-btn {
  background: linear-gradient(135deg, #3b82f6 0%, #06b6d4 100%);
}

.light .history-view .cancel-btn {
  border-color: rgba(59, 130, 246, 0.3);
  color: #475569;
}

/* ========== 声纹管理页面样式 ========== */

/* 页面容器 - 暗色模式 */
.dark .speakers-container {
  background: transparent;
  min-height: 100vh;
}

/* 页面容器 - 亮色模式 */
.light .speakers-container {
  background: transparent;
  min-height: 100vh;
}

/* 页面头部 - 暗色模式 */
.dark .speakers-container .page-header {
  background: rgba(26, 26, 46, 0.9);
  backdrop-filter: blur(20px);
  border-bottom: 1px solid rgba(168, 85, 247, 0.2);
}

.dark .speakers-container .page-header h1 {
  color: #e2e8f0;
}

.dark .speakers-container .page-header p {
  color: #94a3b8;
}

.dark .speakers-container .header-icon svg {
  filter: drop-shadow(0 4px 12px rgba(168, 85, 247, 0.4));
}

/* 页面头部 - 亮色模式 */
.light .speakers-container .page-header {
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(20px);
  border-bottom: 1px solid rgba(59, 130, 246, 0.15);
}

.light .speakers-container .page-header h1 {
  color: #1e293b;
}

.light .speakers-container .page-header p {
  color: #64748b;
}

.light .speakers-container .header-icon svg {
  filter: drop-shadow(0 4px 12px rgba(59, 130, 246, 0.3));
}

/* 统计卡片 - 暗色模式 */
.dark .speakers-container .stat-card {
  background: rgba(26, 26, 46, 0.9);
  backdrop-filter: blur(20px);
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.3);
  border: 1px solid rgba(168, 85, 247, 0.2);
}

.dark .speakers-container .stat-value {
  color: #e2e8f0;
}

.dark .speakers-container .stat-label {
  color: #94a3b8;
}

/* 统计卡片 - 亮色模式 */
.light .speakers-container .stat-card {
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(20px);
  box-shadow: 0 4px 15px rgba(0, 0, 0, 0.08);
  border: 1px solid rgba(59, 130, 246, 0.15);
}

.light .speakers-container .stat-value {
  color: #0f172a;
}

.light .speakers-container .stat-label {
  color: #64748b;
}

/* 说话人卡片 - 暗色模式 */
.dark .speakers-container .speaker-card {
  background: rgba(26, 26, 46, 0.9);
  backdrop-filter: blur(20px);
  border: 1px solid rgba(168, 85, 247, 0.2);
}

.dark .speakers-container .speaker-card:hover {
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.4), 0 0 40px rgba(168, 85, 247, 0.15);
  border-color: rgba(168, 85, 247, 0.4);
}

.dark .speakers-container .speaker-name {
  color: #e2e8f0;
}

.dark .speakers-container .speaker-meta {
  color: #94a3b8;
}

/* 说话人卡片 - 亮色模式 */
.light .speakers-container .speaker-card {
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(20px);
  border: 1px solid rgba(59, 130, 246, 0.15);
}

.light .speakers-container .speaker-card:hover {
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.1);
  border-color: rgba(59, 130, 246, 0.3);
}

.light .speakers-container .speaker-name {
  color: #1e293b;
}

.light .speakers-container .speaker-meta {
  color: #64748b;
}

/* 空状态 - 暗色模式 */
.dark .speakers-container .empty-state {
  background: rgba(26, 26, 46, 0.9);
  backdrop-filter: blur(20px);
  border: 1px solid rgba(168, 85, 247, 0.2);
}

/* 空状态 - 亮色模式 */
.light .speakers-container .empty-state {
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(20px);
  border: 1px solid rgba(59, 130, 246, 0.15);
}

/* 注册弹窗 - 暗色模式 */
.dark .speakers-container .register-dialog .el-dialog__header {
  background: rgba(26, 26, 46, 0.95);
  border-bottom: 1px solid rgba(168, 85, 247, 0.2);
}

.dark .speakers-container .register-dialog .el-dialog__body {
  background: rgba(26, 26, 46, 0.95);
}

.dark .speakers-container .upload-area .el-upload-dragger {
  background: rgba(26, 26, 46, 0.8);
  border: 1px dashed rgba(168, 85, 247, 0.4);
}

.dark .speakers-container .upload-icon {
  color: #94a3b8;
}

.dark .speakers-container .upload-text {
  color: #cbd5e1;
}

.dark .speakers-container .upload-hint {
  color: #64748b;
}

.dark .speakers-container .file-info {
  background: rgba(168, 85, 247, 0.15);
  color: #e2e8f0;
}

/* 注册弹窗 - 亮色模式 */
.light .speakers-container .register-dialog .el-dialog__header {
  background: rgba(255, 255, 255, 0.95);
  border-bottom: 1px solid rgba(59, 130, 246, 0.15);
}

.light .speakers-container .register-dialog .el-dialog__body {
  background: rgba(255, 255, 255, 0.95);
}

.light .speakers-container .upload-area .el-upload-dragger {
  background: rgba(255, 255, 255, 0.9);
  border: 1px dashed rgba(59, 130, 246, 0.3);
}

.light .speakers-container .upload-icon {
  color: #64748b;
}

.light .speakers-container .upload-text {
  color: #475569;
}

.light .speakers-container .upload-hint {
  color: #94a3b8;
}

.light .speakers-container .file-info {
  background: rgba(59, 130, 246, 0.1);
  color: #334155;
}

/* ========== 主页面样式 ========== */

/* Hero区域 - 暗色模式 */
.dark .hero-section {
  background: rgba(26, 26, 46, 0.6);
  border: 1px solid rgba(168, 85, 247, 0.2);
}

.dark .hero-title {
  color: #e2e8f0;
}

.dark .hero-highlight {
  background: linear-gradient(135deg, #a855f7 0%, #ec4899 50%, #06b6d4 100%);
}

.dark .hero-desc {
  color: #94a3b8;
}

/* Hero区域 - 亮色模式 */
.light .hero-section {
  background: rgba(255, 255, 255, 0.8);
  border: 1px solid rgba(59, 130, 246, 0.15);
}

.light .hero-title {
  color: #1e293b;
}

.light .hero-highlight {
  background: linear-gradient(135deg, #3b82f6 0%, #06b6d4 100%);
}

.light .hero-desc {
  color: #64748b;
}

/* 上传区域 - 暗色模式 */
.dark .upload-section {
  background: rgba(26, 26, 46, 0.6);
  border: 1px dashed rgba(168, 85, 247, 0.4);
}

.dark .upload-section:hover {
  border-color: rgba(168, 85, 247, 0.6);
  box-shadow: 0 0 40px rgba(168, 85, 247, 0.2);
}

.dark .upload-icon {
  color: #a855f7;
}

.dark .upload-text {
  color: #e2e8f0;
}

.dark .upload-hint {
  color: #64748b;
}

/* 上传区域 - 亮色模式 */
.light .upload-section {
  background: rgba(255, 255, 255, 0.8);
  border: 1px dashed rgba(59, 130, 246, 0.4);
}

.light .upload-section:hover {
  border-color: rgba(59, 130, 246, 0.6);
  box-shadow: 0 0 30px rgba(59, 130, 246, 0.15);
}

.light .upload-icon {
  color: #3b82f6;
}

.light .upload-text {
  color: #1e293b;
}

.light .upload-hint {
  color: #64748b;
}

/* 按钮 - 暗色模式 */
.dark .process-btn {
  background: linear-gradient(135deg, #a855f7 0%, #ec4899 100%);
  box-shadow: 0 4px 15px rgba(168, 85, 247, 0.4);
}

.dark .process-btn:hover {
  background: linear-gradient(135deg, #c084fc 0%, #f472b6 100%);
}

/* 按钮 - 亮色模式 */
.light .process-btn {
  background: linear-gradient(135deg, #3b82f6 0%, #06b6d4 100%);
  box-shadow: 0 4px 15px rgba(59, 130, 246, 0.4);
}

.light .process-btn:hover {
  background: linear-gradient(135deg, #60a5fa 0%, #22d3ee 100%);
}

/* 进度和面板 - 暗色模式 */
.dark .progress-section {
  background: rgba(26, 26, 46, 0.8);
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.2), 0 0 40px rgba(168, 85, 247, 0.1);
  border-color: rgba(168, 85, 247, 0.2);
}

.dark .progress-label {
  color: #94a3b8;
}

.dark .progress-percentage {
  color: #e2e8f0;
}

.dark .progress-bar {
  background: rgba(168, 85, 247, 0.3);
}

.dark .progress-bar-inner {
  background: linear-gradient(90deg, #a855f7 0%, #ec4899 50%, #06b6d4 100%);
}

.dark .panel {
  background: rgba(26, 26, 46, 0.8);
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.2);
  border-color: rgba(168, 85, 247, 0.2);
}

.dark .panel-title {
  color: #e2e8f0;
}

/* 进度和面板 - 亮色模式 */
.light .progress-section {
  background: rgba(255, 255, 255, 0.85);
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.05);
  border-color: rgba(59, 130, 246, 0.1);
}

.light .progress-label {
  color: #64748b;
}

.light .progress-percentage {
  color: #1e293b;
}

.light .progress-bar {
  background: rgba(59, 130, 246, 0.2);
}

.light .progress-bar-inner {
  background: linear-gradient(90deg, #3b82f6 0%, #06b6d4 100%);
}

.light .panel {
  background: rgba(255, 255, 255, 0.85);
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.05);
  border-color: rgba(59, 130, 246, 0.1);
}

.light .panel-title {
  color: #1e293b;
}

/* 统计卡片 - 暗色模式 */
.dark .stat-card {
  background: rgba(26, 26, 46, 0.8);
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.2);
  border-color: rgba(168, 85, 247, 0.2);
}

.dark .stat-card .stat-icon {
  color: #a855f7;
}

.dark .stat-card .stat-value {
  color: #e2e8f0;
}

.dark .stat-card .stat-label {
  color: #94a3b8;
}

/* 统计卡片 - 亮色模式 */
.light .stat-card {
  background: rgba(255, 255, 255, 0.85);
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.05);
  border-color: rgba(59, 130, 246, 0.1);
}

.light .stat-card .stat-icon {
  color: #3b82f6;
}

.light .stat-card .stat-value {
  color: #1e293b;
}

.light .stat-card .stat-label {
  color: #64748b;
}

/* 标签页 - 暗色模式 */
.dark .elegant-tabs .el-tabs__header {
  background: rgba(26, 26, 46, 0.8);
  border-bottom: 1px solid rgba(168, 85, 247, 0.2);
}

.dark .elegant-tabs .el-tabs__item {
  color: #94a3b8;
}

.dark .elegant-tabs .el-tabs__item.is-active {
  background: rgba(168, 85, 247, 0.2);
  color: #e2e8f0;
}

/* 标签页 - 亮色模式 */
.light .elegant-tabs .el-tabs__header {
  background: rgba(255, 255, 255, 0.85);
  border-bottom: 1px solid rgba(59, 130, 246, 0.15);
}

.light .elegant-tabs .el-tabs__item {
  color: #64748b;
}

.light .elegant-tabs .el-tabs__item.is-active {
  background: rgba(59, 130, 246, 0.12);
  color: #1e40af;
}

/* 结果内容 - 暗色模式 */
.dark .result-content {
  color: #cbd5e1;
}

.dark .summary-box {
  background: rgba(168, 85, 247, 0.1);
  border-color: rgba(168, 85, 247, 0.2);
}

.dark .keyword-badge {
  background: rgba(168, 85, 247, 0.2);
  color: #e2e8f0;
}

.dark .action-item {
  background: rgba(26, 26, 46, 0.8);
  border-color: rgba(168, 85, 247, 0.2);
}

.dark .action-item-name {
  color: #e2e8f0;
}

.dark .action-item-assignee {
  background: rgba(168, 85, 247, 0.3);
  color: #e2e8f0;
}

/* 结果内容 - 亮色模式 */
.light .result-content {
  color: #334155;
}

.light .summary-box {
  background: rgba(59, 130, 246, 0.08);
  border-color: rgba(59, 130, 246, 0.15);
}

.light .keyword-badge {
  background: rgba(59, 130, 246, 0.15);
  color: #475569;
}

.light .action-item {
  background: rgba(255, 255, 255, 0.9);
  border-color: rgba(59, 130, 246, 0.15);
}

.light .action-item-name {
  color: #1e293b;
}

.light .action-item-assignee {
  background: rgba(59, 130, 246, 0.15);
  color: #3b82f6;
}

/* 复制按钮 - 暗色模式 */
.dark .copy-full-btn {
  background: rgba(168, 85, 247, 0.2);
  color: #e2e8f0;
}

.dark .copy-full-btn:hover {
  background: rgba(168, 85, 247, 0.3);
}

/* 复制按钮 - 亮色模式 */
.light .copy-full-btn {
  background: rgba(59, 130, 246, 0.1);
  color: #475569;
}

.light .copy-full-btn:hover {
  background: rgba(59, 130, 246, 0.15);
}

/* 消息框样式 */
.custom-message-box {
  border-radius: 20px !important;
}

.custom-message-box .el-message-box__btns button {
  border-radius: 40px !important;
}
</style>