<template>
  <div class="fixed top-4 right-4 z-50 flex flex-col gap-2">
    <TransitionGroup name="toast">
      <div
        v-for="toast in toasts"
        :key="toast.id"
        class="flex items-start gap-2 p-4 rounded-lg shadow-lg min-w-[300px] transform transition-all duration-300"
        :class="[
          toast.color === 'green'
            ? 'bg-green-50 text-green-900'
            : toast.color === 'red'
            ? 'bg-red-50 text-red-900'
            : toast.color === 'yellow'
            ? 'bg-yellow-50 text-yellow-900'
            : 'bg-blue-50 text-blue-900',
        ]"
      >
        <div class="flex-1">
          <h3 class="font-medium">{{ toast.title }}</h3>
          <p v-if="toast.description" class="text-sm opacity-90">
            {{ toast.description }}
          </p>
        </div>
        <button
          @click="remove(toast.id)"
          class="p-1 hover:bg-black/5 rounded cursor-pointer"
        >
          <Icon icon="mdi:close" class="w-4 h-4" />
        </button>
      </div>
    </TransitionGroup>
  </div>
</template>

<script setup lang="ts">
import { Icon } from "@iconify/vue";

const { toasts, remove } = useCustomToast();
</script>

<style scoped>
.toast-enter-active,
.toast-leave-active {
  transition: all 0.3s ease;
}

.toast-enter-from {
  opacity: 0;
  transform: translateX(30px);
}

.toast-leave-to {
  opacity: 0;
  transform: translateX(30px);
}
</style>
