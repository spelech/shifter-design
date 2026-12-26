<script setup lang="ts">
import { ref, computed } from 'vue'

type KitMode = 'lean' | 'full'

const mode = ref<KitMode>('lean')
const copied = ref(false)

const LEAN_KIT = [
  '5537T951 2',
  '47065T259 1',
  '9573K32 2',
  '7779K62 2',
  '3408A87 1',
  '4830K138 1',
  '50785K142 2',
  '91259A621 2',
  '91259A591 1',
  '6338K453 2',
  '98380A133 2'
].join('\n')

const FULL_KIT = [
  '5537T951 2',
  '47065T259 1',
  '9573K32 2',
  '9584K32 2',
  '7779K62 2',
  '3408A87 1',
  '4830K138 1',
  '50785K142 2',
  '91259A621 2',
  '91259A591 1',
  '6338K453 2',
  '98380A133 2',
  '94846A213 1',
  '95615A120 1',
  '7820K11 1',
  '7618K614 1'
].join('\n')

const activeBlock = computed(() => (mode.value === 'lean' ? LEAN_KIT : FULL_KIT))

async function copyOrderBlock() {
  await navigator.clipboard.writeText(activeBlock.value)
  copied.value = true
  setTimeout(() => {
    copied.value = false
  }, 2200)
}
</script>

<template>
  <div class="qo-card">
    <div class="qo-head">
      <div>
        <h3>1-Click McMaster-Carr Quick-Order Paste Block (Public MSRP)</h3>
        <p>
          Open <code>mcmaster.com/orders</code> → click <strong>Paste part numbers and quantities</strong> → paste below.
        </p>
      </div>
      <div class="qo-tabs">
        <button
          type="button"
          :class="['qo-tab', { active: mode === 'lean' }]"
          @click="mode = 'lean'"
        >
          Core Specialty Kit (11 SKUs · $100.89 MSRP)
        </button>
        <button
          type="button"
          :class="['qo-tab', { active: mode === 'full' }]"
          @click="mode = 'full'"
        >
          1-Box All Bulk Packs (16 SKUs · $140.84 MSRP)
        </button>
      </div>
    </div>
    <div class="qo-body">
      <pre class="qo-pre"><code>{{ activeBlock }}</code></pre>
      <button type="button" class="qo-copy-btn" @click="copyOrderBlock">
        {{ copied ? 'Copied to Clipboard!' : 'Copy McMaster Paste Block' }}
      </button>
    </div>
  </div>
</template>

<style scoped>
.qo-card {
  background: var(--vp-c-bg-soft);
  border: 1px solid var(--vp-c-divider);
  border-radius: 12px;
  padding: 16px 18px;
  margin: 16px 0;
}

.qo-head {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  flex-wrap: wrap;
  gap: 12px;
  margin-bottom: 12px;
}

.qo-head h3 {
  margin: 0 0 4px;
  font-size: 1.05rem;
}

.qo-head p {
  margin: 0;
  font-size: 0.86rem;
  color: var(--vp-c-text-2);
}

.qo-tabs {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

.qo-tab {
  min-height: 32px;
  padding: 5px 11px;
  border-radius: 7px;
  border: 1px solid var(--vp-c-divider);
  background: var(--vp-c-bg);
  color: var(--vp-c-text-2);
  font-size: 0.8rem;
  font-weight: 600;
  cursor: pointer;
}

.qo-tab.active {
  border-color: var(--vp-c-brand-1);
  color: var(--vp-c-brand-1);
  background: var(--vp-c-brand-soft);
}

.qo-body {
  display: flex;
  align-items: stretch;
  gap: 12px;
  flex-wrap: wrap;
}

.qo-pre {
  flex: 1 1 260px;
  margin: 0 !important;
  padding: 10px 14px !important;
  background: #0b1120 !important;
  color: #e2e8f0;
  border-radius: 8px;
  font-size: 0.82rem;
  line-height: 1.45;
  overflow-x: auto;
}

.qo-copy-btn {
  min-height: 40px;
  padding: 10px 18px;
  border-radius: 8px;
  border: 1px solid #2563eb;
  background: #2563eb;
  color: #ffffff;
  font-weight: 600;
  font-size: 0.88rem;
  cursor: pointer;
  align-self: flex-start;
}

.qo-copy-btn:hover {
  background: #1d4ed8;
}
</style>
