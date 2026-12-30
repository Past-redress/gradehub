import { reactive } from 'vue'

const state = reactive({ items: [] })
let seed = 0

function remove(id) {
  const index = state.items.findIndex((item) => item.id === id)
  if (index >= 0) state.items.splice(index, 1)
}

function push(message, type = 'success', duration = 2800) {
  const id = ++seed
  state.items.push({ id, message, type })
  window.setTimeout(() => remove(id), duration)
  return id
}

export function useToast() {
  return {
    toasts: state.items,
    success: (message) => push(message, 'success'),
    error: (message) => push(message, 'error', 3600),
    info: (message) => push(message, 'info', 3000),
    remove,
  }
}
