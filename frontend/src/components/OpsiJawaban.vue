<script setup>
// Tombol A-E. Saat `tampil`, warna menunjukkan kunci (TWK/TIU) atau skor tiap opsi (TKP).
const props = defineProps({ modelValue: String, kunci: String, skor: Object, tampil: Boolean })
const emit = defineEmits(['update:modelValue'])

const kelas = (h) => {
  if (!props.tampil) return props.modelValue === h ? 'pilih' : ''
  if (props.skor) return props.skor[h] === 5 ? 'benar' : props.modelValue === h ? 'pilih' : ''
  if (h === props.kunci) return 'benar'
  return props.modelValue === h ? 'salah' : ''
}
</script>

<template>
  <div class="opsi" role="group" aria-label="Pilihan jawaban">
    <button
      v-for="h in ['A', 'B', 'C', 'D', 'E']"
      :key="h"
      :class="kelas(h)"
      :disabled="tampil"
      :aria-pressed="modelValue === h"
      @click="emit('update:modelValue', modelValue === h ? '' : h)"
    >
      {{ h }}<span v-if="tampil && skor" class="skor">skor {{ skor[h] }}</span>
    </button>
  </div>
</template>
