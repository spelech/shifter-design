<script setup lang="ts">
import { ref, computed } from 'vue'
import { withBase } from 'vitepress'

const props = withDefaults(
  defineProps<{
    height?: string
  }>(),
  {
    height: '840px'
  }
)

const isTheater = ref(false)
const simUrl = computed(() => withBase('/sim/index.html'))

function toggleTheater() {
  isTheater.value = !isTheater.value
}
</script>

<template>
  <div :class="['sim-shell', { 'sim-theater': isTheater }]">
    <div class="sim-toolbar">
      <div class="sim-badges">
        <span class="sim-dot"></span>
        <strong>Interactive WebGL Lab (v6.4)</strong>
        <span class="sim-meta">26 Articulated Meshes · Live Detent &amp; Die-Spring Physics</span>
      </div>
      <div class="sim-actions">
        <button type="button" class="sim-btn" @click="toggleTheater">
          {{ isTheater ? 'Exit Theater Mode' : 'Expand Theater Mode' }}
        </button>
        <a :href="simUrl" target="_blank" rel="noopener" class="sim-btn sim-btn-secondary">
          Open Full Tab ↗
        </a>
      </div>
    </div>
    <iframe
      :src="simUrl"
      title="Sequential Sim Shifter v6.4 Interactive 3D Simulator"
      class="sim-iframe"
      :style="isTheater ? undefined : { height: props.height }"
      loading="lazy"
      allow="autoplay"
    ></iframe>
  </div>
</template>

<style scoped>
.sim-shell {
  border: 1px solid var(--vp-c-divider);
  border-radius: 12px;
  overflow: hidden;
  background: #0b1120;
  margin: 16px 0 24px;
  box-shadow: 0 12px 32px rgba(0, 0, 0, 0.35);
}

.sim-shell.sim-theater {
  position: fixed;
  inset: 0;
  z-index: 200;
  margin: 0;
  border-radius: 0;
  display: flex;
  flex-direction: column;
}

.sim-toolbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 10px;
  padding: 10px 14px;
  background: #111827;
  border-bottom: 1px solid rgba(148, 163, 184, 0.2);
}

.sim-badges {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 8px;
  color: #f8fafc;
  font-size: 0.9rem;
}

.sim-dot {
  width: 9px;
  height: 9px;
  border-radius: 50%;
  background: #22c55e;
  box-shadow: 0 0 8px #22c55e;
}

.sim-meta {
  color: #94a3b8;
  font-size: 0.8rem;
  font-family: var(--vp-font-family-mono);
}

.sim-actions {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

.sim-btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-height: 32px;
  padding: 6px 12px;
  border-radius: 7px;
  font-size: 0.82rem;
  font-weight: 600;
  cursor: pointer;
  border: 1px solid #3b82f6;
  background: #2563eb;
  color: #ffffff !important;
  text-decoration: none !important;
  transition: opacity 0.15s ease;
}

.sim-btn:hover {
  opacity: 0.9;
}

.sim-btn-secondary {
  background: rgba(148, 163, 184, 0.14);
  border-color: rgba(148, 163, 184, 0.35);
  color: #e2e8f0 !important;
}

.sim-iframe {
  width: 100%;
  border: 0;
  display: block;
  background: #0b1120;
}

.sim-shell.sim-theater .sim-iframe {
  flex: 1;
  height: 100% !important;
}

@media (max-width: 768px) {
  .sim-meta {
    display: none;
  }
}
</style>
