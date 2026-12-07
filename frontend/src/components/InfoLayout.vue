<script setup>
import PublikLayout from './PublikLayout.vue'

defineProps({ judul: String, sub: String })
</script>

<template>
  <PublikLayout>
    <main class="in">
      <div class="isi">
        <h1 class="display">{{ judul }}</h1>
        <p v-if="sub" class="muted">{{ sub }}</p>
        <slot />
      </div>
    </main>
  </PublikLayout>
</template>

<style scoped>
main {
  padding-top: 36px;
  padding-bottom: 20px;
}

.isi {
  max-width: 820px;
  line-height: 1.7;
}

.isi h1 {
  font-size: 2.2rem;
  font-weight: 600;
  margin: 0 0 4px;
}

.isi :deep(h2) {
  font-size: 1.15rem;
  margin: 28px 0 6px;
}

.isi :deep(p),
.isi :deep(li) {
  margin: 6px 0;
}
</style>
