interface Toast {
  id: string;
  title: string;
  description?: string;
  color?: 'green' | 'red' | 'yellow' | 'blue';
  duration?: number;
}

export const useCustomToast = () => {
  const toasts = useState<Toast[]>('toasts', () => []);

  const add = (toast: Omit<Toast, 'id'>) => {
    const id = Math.random().toString(36).substring(2, 9);
    const duration = toast.duration || 3000;

    toasts.value.push({
      id,
      ...toast,
    });

    setTimeout(() => {
      remove(id);
    }, duration);
  };

  const remove = (id: string) => {
    toasts.value = toasts.value.filter(t => t.id !== id);
  };

  return {
    toasts,
    add,
    remove,
  };
}; 