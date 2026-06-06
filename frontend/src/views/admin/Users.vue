<template>
  <div>
    <h2>用户管理</h2>
    <el-radio-group v-model="filterRole" @change="loadData" style="margin: 15px 0">
      <el-radio-button label="">全部</el-radio-button>
      <el-radio-button label="student">学生</el-radio-button>
      <el-radio-button label="teacher">教师</el-radio-button>
      <el-radio-button label="admin">管理员</el-radio-button>
    </el-radio-group>
    <el-table :data="users">
      <el-table-column prop="id" label="ID" width="80" />
      <el-table-column prop="username" label="用户名" />
      <el-table-column prop="real_name" label="姓名" />
      <el-table-column prop="student_id" label="学号/工号" />
      <el-table-column prop="phone" label="电话" />
      <el-table-column prop="role" label="角色">
        <template #default="scope">
          <el-tag v-if="scope.row.role === 'admin'" type="danger">管理员</el-tag>
          <el-tag v-else-if="scope.row.role === 'teacher'" type="warning">教师</el-tag>
          <el-tag v-else type="primary">学生</el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="is_active" label="状态" width="100">
        <template #default="scope">
          <el-tag :type="scope.row.is_active ? 'success' : 'danger'">{{ scope.row.is_active ? '正常' : '禁用' }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column label="操作" width="100">
        <template #default="scope">
          <el-switch
            v-model="scope.row.is_active"
            :active-text="scope.row.is_active ? '启用' : '禁用'"
            inline-prompt
            @change="val => handleStatusChange(scope.row, val)"
          />
        </template>
      </el-table-column>
      <el-table-column label="最近操作人" width="120">
        <template #default="scope">
          {{ scope.row.status_updated_by_name || '-' }}
        </template>
      </el-table-column>
      <el-table-column label="最近操作时间" width="180">
        <template #default="scope">
          {{ scope.row.status_updated_at ? formatTime(scope.row.status_updated_at) : '-' }}
        </template>
      </el-table-column>
      <el-table-column prop="created_at" label="注册时间" width="180">
        <template #default="scope">
          {{ formatTime(scope.row.created_at) }}
        </template>
      </el-table-column>
    </el-table>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import request from '../../api/request'
import { useUserStore } from '../../stores/user'

const users = ref([])
const filterRole = ref('')
const userStore = useUserStore()

const formatTime = (t) => {
  if (!t) return '-'
  const d = new Date(t)
  const pad = n => String(n).padStart(2, '0')
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())} ${pad(d.getHours())}:${pad(d.getMinutes())}:${pad(d.getSeconds())}`
}

const loadData = async () => {
  const params = filterRole.value ? `?role=${filterRole.value}` : ''
  users.value = await request.get('/admin/users' + params)
}

const handleStatusChange = async (row, newVal) => {
  const action = newVal ? '启用' : '禁用'
  const targetName = row.real_name || row.username
  try {
    await ElMessageBox.confirm(`确定要${action}用户「${targetName}」吗？`, '确认操作', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
  } catch {
    row.is_active = !newVal
    return
  }
  try {
    const updated = await request.put(`/admin/users/${row.id}/status`, { is_active: newVal })
    Object.assign(row, updated)
    ElMessage.success(`${action}成功`)
  } catch (e) {
    row.is_active = !newVal
  }
}

onMounted(loadData)
</script>
