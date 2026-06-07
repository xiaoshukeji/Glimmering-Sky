<template>
  <div class="app-container">
    <el-container>
      <el-header class="app-header">
        <div class="header-left">
          <el-icon :size="28" color="#2563EB"><Star /></el-icon>
          <span class="header-title">琳琅天穹 AI-OCR</span>
          <span class="header-subtitle">树融创新科技集团</span>
        </div>
        <div class="header-right">
          <el-tag type="primary" effect="plain" size="small">v2.0 桌面版</el-tag>
        </div>
      </el-header>

      <el-container>
        <el-aside class="app-sidebar" width="220px">
          <el-menu
            :default-active="currentRoute"
            router
            class="sidebar-menu"
            background-color="transparent"
            text-color="#475569"
            active-text-color="#2563EB"
          >
            <el-menu-item index="/dashboard">
              <el-icon><DataBoard /></el-icon>
              <span>首页概览</span>
            </el-menu-item>
            <el-menu-item index="/ocr">
              <el-icon><Document /></el-icon>
              <span>OCR 识别</span>
            </el-menu-item>
            <el-menu-item index="/ai">
              <el-icon><MagicStick /></el-icon>
              <span>AI 增强</span>
            </el-menu-item>
            <el-menu-item index="/history">
              <el-icon><Clock /></el-icon>
              <span>历史记录</span>
            </el-menu-item>
            <el-menu-item index="/settings">
              <el-icon><Setting /></el-icon>
              <span>系统设置</span>
            </el-menu-item>
          </el-menu>
        </el-aside>

        <el-main class="app-main">
          <router-view />
        </el-main>
      </el-container>
    </el-container>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute } from 'vue-router'

const route = useRoute()
const currentRoute = computed(() => route.path)
</script>
