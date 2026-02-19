# Cookbook: Add a New Frontend Layer

This cookbook provides a step-by-step guide for creating new Nuxt layers in the frontend application. We'll walk through creating a complete feature layer with components, composables, stores, and pages, following the patterns established in this codebase.

## Table of Contents

- [Overview](#overview)
- [Prerequisites](#prerequisites)
- [Step 1: Create the Layer Structure](#step-1-create-the-layer-structure)
- [Step 2: Configure the Layer](#step-2-configure-the-layer)
- [Step 3: Create Components](#step-3-create-components)
- [Step 4: Create Composables](#step-4-create-composables)
- [Step 5: Create a Pinia Store](#step-5-create-a-pinia-store)
- [Step 6: Create Pages](#step-6-create-pages)
- [Step 7: Add TypeScript Types](#step-7-add-typescript-types)
- [Step 8: Register the Layer](#step-8-register-the-layer)
- [Step 9: Add Layer Documentation](#step-9-add-layer-documentation)
- [Step 10: Write Tests](#step-10-write-tests)
- [Complete Example](#complete-example)
- [Best Practices](#best-practices)
- [Troubleshooting](#troubleshooting)

---

## Overview

This guide demonstrates how to add a new Nuxt layer following the established patterns in this codebase. The example creates a "Shop" layer with products, cart functionality, and checkout pages.

### What You'll Learn

- Layer structure and organization
- Component creation with proper prefixing
- Composable patterns for API integration
- Pinia store setup within layers
- Page routing in layers
- TypeScript type definitions
- Layer configuration and dependencies
- Testing layer components

### Why Use Layers?

| Benefit | Description |
|---------|-------------|
| **Modular Organization** | Self-contained feature modules |
| **Clear Boundaries** | Explicit dependencies between domains |
| **Easy Feature Toggling** | Enable/disable entire features |
| **Reduced Git Conflicts** | Team members work in isolated domains |
| **Better Maintainability** | Smaller, focused modules |

---

## Prerequisites

Before starting, ensure you have:

- Frontend application running (`npm run dev` in `apps/frontend`)
- Node.js and npm installed
- Understanding of Vue 3 Composition API
- Familiarity with Nuxt 4 and Pinia basics

### Project Structure Reference

```
apps/frontend/
├── layers/                   # Feature layers
│   ├── base/                 # Infrastructure layer (CD components, utils)
│   ├── site/                 # Layout layer (navbar, sidebar)
│   ├── auth/                 # Authentication layer
│   └── demo/                 # Demo/examples layer
├── nuxt.config.ts            # Main configuration (extends layers)
└── assets/
    └── css/
        └── main.css          # Global styles
```

---

## Step 1: Create the Layer Structure

### 1.1 Option A: Use Nuxi CLI

```bash
# Navigate to frontend directory
cd apps/frontend

# Create layer using Nuxi
npx nuxi init --template layer shop

# Move to layers directory
mv shop layers/shop
```

### 1.2 Option B: Create Manually (Recommended)

Create the layer directory structure manually for more control:

```bash
# Navigate to frontend directory
cd apps/frontend

# Create layer directories
mkdir -p layers/shop/components/Shop
mkdir -p layers/shop/composables
mkdir -p layers/shop/stores
mkdir -p layers/shop/pages/shop
mkdir -p layers/shop/types
mkdir -p layers/shop/middleware
```

### 1.3 Layer Directory Explanation

| Directory | Purpose |
|-----------|---------|
| `components/Shop/` | Feature components with `Shop` prefix |
| `composables/` | Feature composables (auto-imported) |
| `stores/` | Pinia stores for state management |
| `pages/` | Feature routes/pages |
| `types/` | TypeScript type definitions |
| `middleware/` | Route middleware (optional) |

---

## Step 2: Configure the Layer

### 2.1 Create Layer Configuration

Create the layer's `nuxt.config.ts`:

```typescript
// apps/frontend/layers/shop/nuxt.config.ts

/**
 * Shop Layer - Configuration
 *
 * This layer contains all e-commerce features:
 * - Product listing and details
 * - Shopping cart functionality
 * - Checkout process
 *
 * IMPORTANT: This layer depends on the base layer for CD components
 */
export default defineNuxtConfig({
  // Dependency: extends the base layer to access CD components
  extends: ['../base'],

  // Components configuration with prefix
  components: {
    dirs: [{ path: 'components', pathPrefix: true }],
  },

  // Auto-imports for composables, stores, and types
  imports: {
    dirs: ['composables', 'stores', 'types'],
  },
});
```

### 2.2 Understanding Configuration Options

| Option | Purpose |
|--------|---------|
| `extends` | Declare layer dependencies (base layer provides CD components) |
| `components.dirs` | Auto-register components with path prefix |
| `imports.dirs` | Auto-import composables and stores |

### 2.3 Path Prefix Explanation

With `pathPrefix: true`, components are named based on their directory structure:

```
layers/shop/components/Shop/ProductCard.vue → <ShopProductCard>
layers/shop/components/Shop/Cart.vue → <ShopCart>
layers/shop/components/Shop/Checkout.vue → <ShopCheckout>
```

---

## Step 3: Create Components

### 3.1 Create Product Card Component

```vue
<!-- apps/frontend/layers/shop/components/Shop/ProductCard.vue -->
<template>
  <div class="bg-white dark:bg-gray-800 rounded-lg shadow-md overflow-hidden">
    <!-- Product Image -->
    <div class="aspect-square bg-gray-100 dark:bg-gray-700">
      <img
        v-if="product.imageUrl"
        :src="product.imageUrl"
        :alt="product.name"
        class="w-full h-full object-cover"
      />
      <div
        v-else
        class="w-full h-full flex items-center justify-center text-gray-400"
      >
        <span>No image</span>
      </div>
    </div>

    <!-- Product Info -->
    <div class="p-4">
      <h3 class="text-lg font-medium text-gray-900 dark:text-white truncate">
        {{ product.name }}
      </h3>

      <p class="text-sm text-gray-500 dark:text-gray-400 mt-1 line-clamp-2">
        {{ product.description }}
      </p>

      <div class="flex items-center justify-between mt-4">
        <span class="text-xl font-bold text-primary-600 dark:text-primary-400">
          {{ formatPrice(product.price) }}
        </span>

        <CDButton
          :label="$t('shop.addToCart')"
          color="primary"
          size="sm"
          @click="handleAddToCart"
        />
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import type { IProduct } from '../types/IProduct';

interface Props {
  product: IProduct;
}

const props = defineProps<Props>();

const emit = defineEmits<{
  addToCart: [product: IProduct];
}>();

const { t } = useI18n();
const toast = useCustomToast();

const formatPrice = (price: number): string => {
  return new Intl.NumberFormat('en-US', {
    style: 'currency',
    currency: 'USD',
  }).format(price);
};

const handleAddToCart = () => {
  emit('addToCart', props.product);
  toast.add({
    title: t('shop.addedToCart'),
    description: props.product.name,
    color: 'success',
  });
};
</script>
```

### 3.2 Create Cart Component

```vue
<!-- apps/frontend/layers/shop/components/Shop/Cart.vue -->
<template>
  <div class="bg-white dark:bg-gray-800 rounded-lg shadow-md p-4">
    <h2 class="text-xl font-bold mb-4">{{ $t('shop.cart.title') }}</h2>

    <!-- Empty Cart -->
    <div v-if="cartItems.length === 0" class="text-center py-8">
      <p class="text-gray-500">{{ $t('shop.cart.empty') }}</p>
    </div>

    <!-- Cart Items -->
    <div v-else class="space-y-4">
      <ShopCartItem
        v-for="item in cartItems"
        :key="item.product.id"
        :item="item"
        @update-quantity="updateQuantity"
        @remove="removeItem"
      />

      <!-- Cart Total -->
      <div class="border-t pt-4 mt-4">
        <div class="flex justify-between items-center">
          <span class="text-lg font-medium">{{ $t('shop.cart.total') }}</span>
          <span class="text-xl font-bold text-primary-600">
            {{ formatPrice(cartTotal) }}
          </span>
        </div>

        <CDButton
          :label="$t('shop.cart.checkout')"
          color="primary"
          class="w-full mt-4"
          @click="handleCheckout"
        />
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import type { ICartItem } from '../types/ICart';

const shopStore = useShopStore();
const router = useRouter();

const cartItems = computed(() => shopStore.cartItems);
const cartTotal = computed(() => shopStore.cartTotal);

const formatPrice = (price: number): string => {
  return new Intl.NumberFormat('en-US', {
    style: 'currency',
    currency: 'USD',
  }).format(price);
};

const updateQuantity = (productId: string, quantity: number) => {
  shopStore.updateCartItemQuantity(productId, quantity);
};

const removeItem = (productId: string) => {
  shopStore.removeFromCart(productId);
};

const handleCheckout = () => {
  router.push('/shop/checkout');
};
</script>
```

### 3.3 Create Cart Item Component

```vue
<!-- apps/frontend/layers/shop/components/Shop/CartItem.vue -->
<template>
  <div class="flex items-center gap-4 p-3 bg-gray-50 dark:bg-gray-700 rounded-lg">
    <!-- Product Image -->
    <div class="w-16 h-16 bg-gray-200 dark:bg-gray-600 rounded overflow-hidden flex-shrink-0">
      <img
        v-if="item.product.imageUrl"
        :src="item.product.imageUrl"
        :alt="item.product.name"
        class="w-full h-full object-cover"
      />
    </div>

    <!-- Product Details -->
    <div class="flex-1 min-w-0">
      <h4 class="font-medium text-gray-900 dark:text-white truncate">
        {{ item.product.name }}
      </h4>
      <p class="text-sm text-gray-500 dark:text-gray-400">
        {{ formatPrice(item.product.price) }}
      </p>
    </div>

    <!-- Quantity Controls -->
    <div class="flex items-center gap-2">
      <CDButton
        icon="i-heroicons-minus"
        color="neutral"
        size="xs"
        variant="soft"
        @click="decrementQuantity"
      />

      <span class="w-8 text-center font-medium">{{ item.quantity }}</span>

      <CDButton
        icon="i-heroicons-plus"
        color="neutral"
        size="xs"
        variant="soft"
        @click="incrementQuantity"
      />
    </div>

    <!-- Remove Button -->
    <CDButton
      icon="i-heroicons-trash"
      color="error"
      size="xs"
      variant="ghost"
      @click="handleRemove"
    />
  </div>
</template>

<script setup lang="ts">
import type { ICartItem } from '../types/ICart';

interface Props {
  item: ICartItem;
}

const props = defineProps<Props>();

const emit = defineEmits<{
  updateQuantity: [productId: string, quantity: number];
  remove: [productId: string];
}>();

const formatPrice = (price: number): string => {
  return new Intl.NumberFormat('en-US', {
    style: 'currency',
    currency: 'USD',
  }).format(price);
};

const incrementQuantity = () => {
  emit('updateQuantity', props.item.product.id, props.item.quantity + 1);
};

const decrementQuantity = () => {
  if (props.item.quantity > 1) {
    emit('updateQuantity', props.item.product.id, props.item.quantity - 1);
  }
};

const handleRemove = () => {
  emit('remove', props.item.product.id);
};
</script>
```

---

## Step 4: Create Composables

### 4.1 Create Shop API Composable

```typescript
// apps/frontend/layers/shop/composables/useShopApi.ts

import type { IProduct } from '../types/IProduct';
import type { IOrder, IOrderCreate } from '../types/IOrder';

export const useShopApi = () => {
  const config = useRuntimeConfig();
  const toast = useCustomToast();
  const { t } = useI18n();

  const baseUrl = config.public.baseUrl;

  /**
   * Fetch all products
   */
  const fetchProducts = async (): Promise<IProduct[]> => {
    try {
      const response = await $fetch<{ results: IProduct[] }>(
        `${baseUrl}/api/products/`,
        {
          method: 'GET',
          headers: {
            'Content-Type': 'application/json',
          },
        }
      );

      return response.results;
    } catch (error) {
      toast.add({
        title: t('shop.errors.fetchProducts'),
        color: 'error',
      });
      throw error;
    }
  };

  /**
   * Fetch a single product by ID
   */
  const fetchProduct = async (id: string): Promise<IProduct> => {
    try {
      const response = await $fetch<IProduct>(
        `${baseUrl}/api/products/${id}/`,
        {
          method: 'GET',
          headers: {
            'Content-Type': 'application/json',
          },
        }
      );

      return response;
    } catch (error) {
      toast.add({
        title: t('shop.errors.fetchProduct'),
        color: 'error',
      });
      throw error;
    }
  };

  /**
   * Create a new order
   */
  const createOrder = async (orderData: IOrderCreate): Promise<IOrder> => {
    try {
      const response = await $fetch<IOrder>(
        `${baseUrl}/api/orders/`,
        {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
          },
          body: orderData,
        }
      );

      toast.add({
        title: t('shop.orderCreated'),
        description: t('shop.orderNumber', { id: response.id }),
        color: 'success',
      });

      return response;
    } catch (error) {
      toast.add({
        title: t('shop.errors.createOrder'),
        color: 'error',
      });
      throw error;
    }
  };

  return {
    fetchProducts,
    fetchProduct,
    createOrder,
  };
};
```

### 4.2 Create Cart Composable

```typescript
// apps/frontend/layers/shop/composables/useCart.ts

import type { IProduct } from '../types/IProduct';
import type { ICartItem } from '../types/ICart';

export const useCart = () => {
  const shopStore = useShopStore();
  const toast = useCustomToast();
  const { t } = useI18n();

  /**
   * Add a product to the cart
   */
  const addToCart = (product: IProduct, quantity: number = 1) => {
    shopStore.addToCart(product, quantity);
    toast.add({
      title: t('shop.addedToCart'),
      description: product.name,
      color: 'success',
    });
  };

  /**
   * Remove a product from the cart
   */
  const removeFromCart = (productId: string) => {
    shopStore.removeFromCart(productId);
    toast.add({
      title: t('shop.removedFromCart'),
      color: 'info',
    });
  };

  /**
   * Clear the entire cart
   */
  const clearCart = () => {
    shopStore.clearCart();
    toast.add({
      title: t('shop.cartCleared'),
      color: 'info',
    });
  };

  /**
   * Get cart items
   */
  const cartItems = computed<ICartItem[]>(() => shopStore.cartItems);

  /**
   * Get cart total
   */
  const cartTotal = computed<number>(() => shopStore.cartTotal);

  /**
   * Get cart item count
   */
  const cartItemCount = computed<number>(() => shopStore.cartItemCount);

  /**
   * Check if cart is empty
   */
  const isCartEmpty = computed<boolean>(() => shopStore.cartItems.length === 0);

  return {
    addToCart,
    removeFromCart,
    clearCart,
    cartItems,
    cartTotal,
    cartItemCount,
    isCartEmpty,
  };
};
```

---

## Step 5: Create a Pinia Store

### 5.1 Create Shop Store

```typescript
// apps/frontend/layers/shop/stores/shop.ts

import { defineStore } from 'pinia';
import type { IProduct } from '../types/IProduct';
import type { ICartItem } from '../types/ICart';

interface ShopState {
  products: IProduct[];
  cartItems: ICartItem[];
  isLoading: boolean;
  error: string | null;
}

export const useShopStore = defineStore('shop', {
  state: (): ShopState => ({
    products: [],
    cartItems: [],
    isLoading: false,
    error: null,
  }),

  getters: {
    /**
     * Get all products
     */
    allProducts: (state) => state.products,

    /**
     * Get cart total price
     */
    cartTotal: (state): number => {
      return state.cartItems.reduce((total, item) => {
        return total + item.product.price * item.quantity;
      }, 0);
    },

    /**
     * Get total number of items in cart
     */
    cartItemCount: (state): number => {
      return state.cartItems.reduce((count, item) => count + item.quantity, 0);
    },

    /**
     * Check if a product is in the cart
     */
    isInCart: (state) => (productId: string): boolean => {
      return state.cartItems.some((item) => item.product.id === productId);
    },

    /**
     * Get cart item by product ID
     */
    getCartItem: (state) => (productId: string): ICartItem | undefined => {
      return state.cartItems.find((item) => item.product.id === productId);
    },
  },

  actions: {
    /**
     * Set products list
     */
    setProducts(products: IProduct[]) {
      this.products = products;
    },

    /**
     * Set loading state
     */
    setLoading(loading: boolean) {
      this.isLoading = loading;
    },

    /**
     * Set error message
     */
    setError(error: string | null) {
      this.error = error;
    },

    /**
     * Add a product to the cart
     */
    addToCart(product: IProduct, quantity: number = 1) {
      const existingItem = this.cartItems.find(
        (item) => item.product.id === product.id
      );

      if (existingItem) {
        existingItem.quantity += quantity;
      } else {
        this.cartItems.push({ product, quantity });
      }
    },

    /**
     * Update cart item quantity
     */
    updateCartItemQuantity(productId: string, quantity: number) {
      const item = this.cartItems.find((item) => item.product.id === productId);

      if (item) {
        if (quantity <= 0) {
          this.removeFromCart(productId);
        } else {
          item.quantity = quantity;
        }
      }
    },

    /**
     * Remove a product from the cart
     */
    removeFromCart(productId: string) {
      const index = this.cartItems.findIndex(
        (item) => item.product.id === productId
      );

      if (index !== -1) {
        this.cartItems.splice(index, 1);
      }
    },

    /**
     * Clear the entire cart
     */
    clearCart() {
      this.cartItems = [];
    },
  },

  // Enable persistence
  persist: {
    paths: ['cartItems'],
  },
});
```

---

## Step 6: Create Pages

### 6.1 Create Products List Page

```vue
<!-- apps/frontend/layers/shop/pages/shop/index.vue -->
<template>
  <div class="container mx-auto px-4 py-8">
    <!-- Page Header -->
    <div class="flex items-center justify-between mb-8">
      <h1 class="text-3xl font-bold">{{ $t('shop.products.title') }}</h1>

      <!-- Cart Badge -->
      <NuxtLink to="/shop/cart" class="relative">
        <CDButton
          icon="i-heroicons-shopping-cart"
          color="primary"
          variant="soft"
          size="lg"
        />
        <span
          v-if="cartItemCount > 0"
          class="absolute -top-2 -right-2 bg-red-500 text-white text-xs rounded-full w-5 h-5 flex items-center justify-center"
        >
          {{ cartItemCount }}
        </span>
      </NuxtLink>
    </div>

    <!-- Loading State -->
    <div v-if="isLoading" class="flex justify-center py-12">
      <UProgress animation="carousel" />
    </div>

    <!-- Error State -->
    <div v-else-if="error" class="text-center py-12">
      <p class="text-red-500 mb-4">{{ error }}</p>
      <CDButton
        :label="$t('common.retry')"
        @click="loadProducts"
      />
    </div>

    <!-- Products Grid -->
    <div v-else class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6">
      <ShopProductCard
        v-for="product in products"
        :key="product.id"
        :product="product"
        @add-to-cart="handleAddToCart"
      />
    </div>

    <!-- Empty State -->
    <div v-if="!isLoading && products.length === 0" class="text-center py-12">
      <p class="text-gray-500">{{ $t('shop.products.empty') }}</p>
    </div>
  </div>
</template>

<script setup lang="ts">
import type { IProduct } from '../../types/IProduct';

definePageMeta({
  layout: 'default',
});

const shopStore = useShopStore();
const { fetchProducts } = useShopApi();
const { addToCart, cartItemCount } = useCart();

const products = computed(() => shopStore.allProducts);
const isLoading = computed(() => shopStore.isLoading);
const error = computed(() => shopStore.error);

const loadProducts = async () => {
  shopStore.setLoading(true);
  shopStore.setError(null);

  try {
    const data = await fetchProducts();
    shopStore.setProducts(data);
  } catch (err) {
    shopStore.setError('Failed to load products');
  } finally {
    shopStore.setLoading(false);
  }
};

const handleAddToCart = (product: IProduct) => {
  addToCart(product);
};

// Load products on mount
onMounted(() => {
  loadProducts();
});
</script>
```

### 6.2 Create Cart Page

```vue
<!-- apps/frontend/layers/shop/pages/shop/cart.vue -->
<template>
  <div class="container mx-auto px-4 py-8">
    <!-- Page Header -->
    <div class="flex items-center gap-4 mb-8">
      <NuxtLink to="/shop">
        <CDButton
          icon="i-heroicons-arrow-left"
          color="neutral"
          variant="ghost"
        />
      </NuxtLink>
      <h1 class="text-3xl font-bold">{{ $t('shop.cart.title') }}</h1>
    </div>

    <!-- Cart Content -->
    <div class="grid grid-cols-1 lg:grid-cols-3 gap-8">
      <!-- Cart Items -->
      <div class="lg:col-span-2">
        <ShopCart />
      </div>

      <!-- Order Summary -->
      <div class="lg:col-span-1">
        <div class="bg-white dark:bg-gray-800 rounded-lg shadow-md p-6 sticky top-4">
          <h2 class="text-xl font-bold mb-4">{{ $t('shop.cart.summary') }}</h2>

          <div class="space-y-3 mb-6">
            <div class="flex justify-between">
              <span class="text-gray-600 dark:text-gray-400">
                {{ $t('shop.cart.subtotal') }}
              </span>
              <span>{{ formatPrice(cartTotal) }}</span>
            </div>

            <div class="flex justify-between">
              <span class="text-gray-600 dark:text-gray-400">
                {{ $t('shop.cart.shipping') }}
              </span>
              <span>{{ $t('shop.cart.freeShipping') }}</span>
            </div>

            <div class="border-t pt-3 flex justify-between font-bold">
              <span>{{ $t('shop.cart.total') }}</span>
              <span class="text-primary-600">{{ formatPrice(cartTotal) }}</span>
            </div>
          </div>

          <CDButton
            :label="$t('shop.cart.proceedToCheckout')"
            color="primary"
            class="w-full"
            :disabled="isCartEmpty"
            @click="goToCheckout"
          />
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
definePageMeta({
  layout: 'default',
});

const router = useRouter();
const { cartTotal, isCartEmpty } = useCart();

const formatPrice = (price: number): string => {
  return new Intl.NumberFormat('en-US', {
    style: 'currency',
    currency: 'USD',
  }).format(price);
};

const goToCheckout = () => {
  router.push('/shop/checkout');
};
</script>
```

### 6.3 Create Product Detail Page

```vue
<!-- apps/frontend/layers/shop/pages/shop/[id].vue -->
<template>
  <div class="container mx-auto px-4 py-8">
    <!-- Back Button -->
    <NuxtLink to="/shop" class="inline-flex items-center gap-2 text-primary-600 mb-6">
      <span>{{ $t('common.backToList') }}</span>
    </NuxtLink>

    <!-- Loading State -->
    <div v-if="isLoading" class="flex justify-center py-12">
      <UProgress animation="carousel" />
    </div>

    <!-- Product Detail -->
    <div v-else-if="product" class="grid grid-cols-1 md:grid-cols-2 gap-8">
      <!-- Product Image -->
      <div class="aspect-square bg-gray-100 dark:bg-gray-700 rounded-lg overflow-hidden">
        <img
          v-if="product.imageUrl"
          :src="product.imageUrl"
          :alt="product.name"
          class="w-full h-full object-cover"
        />
      </div>

      <!-- Product Info -->
      <div class="space-y-6">
        <h1 class="text-3xl font-bold">{{ product.name }}</h1>

        <p class="text-gray-600 dark:text-gray-400">
          {{ product.description }}
        </p>

        <div class="text-3xl font-bold text-primary-600">
          {{ formatPrice(product.price) }}
        </div>

        <!-- Quantity Selector -->
        <div class="flex items-center gap-4">
          <span class="text-gray-600">{{ $t('shop.quantity') }}:</span>
          <div class="flex items-center gap-2">
            <CDButton
              icon="i-heroicons-minus"
              size="sm"
              color="neutral"
              variant="soft"
              @click="decrementQuantity"
            />
            <span class="w-12 text-center font-medium">{{ quantity }}</span>
            <CDButton
              icon="i-heroicons-plus"
              size="sm"
              color="neutral"
              variant="soft"
              @click="incrementQuantity"
            />
          </div>
        </div>

        <!-- Add to Cart Button -->
        <CDButton
          :label="$t('shop.addToCart')"
          color="primary"
          size="lg"
          class="w-full md:w-auto"
          @click="handleAddToCart"
        />
      </div>
    </div>

    <!-- Not Found -->
    <div v-else class="text-center py-12">
      <p class="text-gray-500">{{ $t('shop.productNotFound') }}</p>
    </div>
  </div>
</template>

<script setup lang="ts">
import type { IProduct } from '../../types/IProduct';

definePageMeta({
  layout: 'default',
});

const route = useRoute();
const { fetchProduct } = useShopApi();
const { addToCart } = useCart();

const product = ref<IProduct | null>(null);
const isLoading = ref(true);
const quantity = ref(1);

const formatPrice = (price: number): string => {
  return new Intl.NumberFormat('en-US', {
    style: 'currency',
    currency: 'USD',
  }).format(price);
};

const incrementQuantity = () => {
  quantity.value++;
};

const decrementQuantity = () => {
  if (quantity.value > 1) {
    quantity.value--;
  }
};

const handleAddToCart = () => {
  if (product.value) {
    addToCart(product.value, quantity.value);
  }
};

// Load product on mount
onMounted(async () => {
  try {
    const id = route.params.id as string;
    product.value = await fetchProduct(id);
  } catch (error) {
    product.value = null;
  } finally {
    isLoading.value = false;
  }
});
</script>
```

---

## Step 7: Add TypeScript Types

### 7.1 Create Product Type

```typescript
// apps/frontend/layers/shop/types/IProduct.ts

export interface IProduct {
  id: string;
  name: string;
  description: string;
  price: number;
  imageUrl?: string;
  category: string;
  inStock: boolean;
  createdAt: string;
  updatedAt: string;
}

export interface IProductCreate {
  name: string;
  description: string;
  price: number;
  imageUrl?: string;
  category: string;
}

export interface IProductUpdate {
  name?: string;
  description?: string;
  price?: number;
  imageUrl?: string;
  category?: string;
}
```

### 7.2 Create Cart Type

```typescript
// apps/frontend/layers/shop/types/ICart.ts

import type { IProduct } from './IProduct';

export interface ICartItem {
  product: IProduct;
  quantity: number;
}

export interface ICart {
  items: ICartItem[];
  total: number;
}
```

### 7.3 Create Order Type

```typescript
// apps/frontend/layers/shop/types/IOrder.ts

import type { ICartItem } from './ICart';

export interface IOrder {
  id: string;
  items: ICartItem[];
  total: number;
  status: OrderStatus;
  shippingAddress: IShippingAddress;
  createdAt: string;
  updatedAt: string;
}

export interface IOrderCreate {
  items: {
    productId: string;
    quantity: number;
  }[];
  shippingAddress: IShippingAddress;
}

export interface IShippingAddress {
  fullName: string;
  addressLine1: string;
  addressLine2?: string;
  city: string;
  state: string;
  postalCode: string;
  country: string;
}

export enum OrderStatus {
  PENDING = 'pending',
  PROCESSING = 'processing',
  SHIPPED = 'shipped',
  DELIVERED = 'delivered',
  CANCELLED = 'cancelled',
}
```

### 7.4 Create Types Index

```typescript
// apps/frontend/layers/shop/types/index.ts

export * from './IProduct';
export * from './ICart';
export * from './IOrder';
```

---

## Step 8: Register the Layer

### 8.1 Add Layer to Main Configuration

Update the main `nuxt.config.ts` to include the new layer:

```typescript
// apps/frontend/nuxt.config.ts

export default defineNuxtConfig({
  compatibilityDate: "2024-11-01",
  devtools: { enabled: true },

  modules: ["@nuxt/ui"],

  css: ["~/assets/css/main.css"],

  // Layers configuration (order matters: base first)
  extends: [
    "./layers/base",   // Base layer: CD components, composables, plugins
    "./layers/site",   // Site layer: layout, navbar, sidebar
    "./layers/auth",   // Auth layer: authentication, stores, user types
    "./layers/shop",   // Shop layer: e-commerce functionality  <-- ADD THIS
    "./layers/demo",   // Demo layer: examples (last)
  ],

  build: {
    transpile: [
      "@vuepic/vue-datepicker",
    ],
  },

  runtimeConfig: {
    public: {
      baseUrl: process.env.BASE_URL,
    },
  },
});
```

### 8.2 Layer Order Rules

| Position | Layer Type | Reason |
|----------|-----------|--------|
| First | `base` | Provides infrastructure for all layers |
| Early | `site` | Provides layouts for other layers |
| Middle | Feature layers | Business logic layers |
| Last | `demo` | Depends on all other layers for demos |

---

## Step 9: Add Layer Documentation

### 9.1 Create Layer README

```markdown
<!-- apps/frontend/layers/shop/README.md -->

# Shop Layer

This layer contains all e-commerce functionality for the application.

## Structure

\`\`\`
layers/shop/
├── components/
│   └── Shop/                 # Shop-prefixed components
│       ├── ProductCard.vue
│       ├── Cart.vue
│       ├── CartItem.vue
│       └── Checkout.vue
├── composables/
│   ├── useShopApi.ts         # API calls for shop
│   └── useCart.ts            # Cart management
├── stores/
│   └── shop.ts               # Pinia store for shop state
├── pages/
│   └── shop/
│       ├── index.vue         # Products list (/shop)
│       ├── cart.vue          # Cart page (/shop/cart)
│       ├── checkout.vue      # Checkout (/shop/checkout)
│       └── [id].vue          # Product detail (/shop/:id)
├── types/
│   ├── IProduct.ts           # Product types
│   ├── ICart.ts              # Cart types
│   ├── IOrder.ts             # Order types
│   └── index.ts              # Type exports
├── nuxt.config.ts            # Layer configuration
└── README.md                 # This file
\`\`\`

## Dependencies

This layer depends on:

- **Base Layer**: For CD components (`CDButton`, `CDInput`, etc.)
- **Base Layer**: For `useCustomToast()` composable

## Components

| Component | Usage |
|-----------|-------|
| `<ShopProductCard>` | Display product in grid |
| `<ShopCart>` | Shopping cart with items |
| `<ShopCartItem>` | Individual cart item |
| `<ShopCheckout>` | Checkout form |

## Composables

| Composable | Purpose |
|------------|---------|
| `useShopApi()` | API calls (fetchProducts, createOrder) |
| `useCart()` | Cart operations (add, remove, clear) |

## Store

| Store | State |
|-------|-------|
| `useShopStore()` | Products, cart items, loading, errors |

## Routes

| Route | Page | Description |
|-------|------|-------------|
| `/shop` | Products list | Browse all products |
| `/shop/cart` | Shopping cart | View and manage cart |
| `/shop/checkout` | Checkout | Complete purchase |
| `/shop/:id` | Product detail | View single product |

## Usage Example

\`\`\`vue
<template>
  <div>
    <ShopProductCard
      v-for="product in products"
      :key="product.id"
      :product="product"
      @add-to-cart="addToCart"
    />
  </div>
</template>

<script setup lang="ts">
const { addToCart } = useCart();
const shopStore = useShopStore();
const products = computed(() => shopStore.allProducts);
</script>
\`\`\`
```

---

## Step 10: Write Tests

### 10.1 Create Test Directory

```bash
mkdir -p apps/frontend/layers/shop/components/Shop
mkdir -p apps/frontend/layers/shop/stores
mkdir -p apps/frontend/layers/shop/composables
```

### 10.2 Create Component Tests

```typescript
// apps/frontend/layers/shop/components/Shop/ProductCard.spec.ts

import { mount } from '@vue/test-utils';
import { describe, it, expect, beforeEach, vi } from 'vitest';
import ProductCard from './ProductCard.vue';

// Mock composables
vi.mock('#imports', () => ({
  useI18n: () => ({ t: (key: string) => key }),
  useCustomToast: () => ({ add: vi.fn() }),
}));

describe('ProductCard', () => {
  const mockProduct = {
    id: '1',
    name: 'Test Product',
    description: 'Test description',
    price: 99.99,
    imageUrl: 'https://example.com/image.jpg',
    category: 'test',
    inStock: true,
    createdAt: '2024-01-01',
    updatedAt: '2024-01-01',
  };

  let wrapper;

  beforeEach(() => {
    wrapper = mount(ProductCard, {
      props: {
        product: mockProduct,
      },
      global: {
        stubs: {
          CDButton: true,
        },
      },
    });
  });

  it('renders product name', () => {
    expect(wrapper.text()).toContain('Test Product');
  });

  it('renders product description', () => {
    expect(wrapper.text()).toContain('Test description');
  });

  it('renders formatted price', () => {
    expect(wrapper.text()).toContain('$99.99');
  });

  it('emits addToCart event when button clicked', async () => {
    await wrapper.findComponent({ name: 'CDButton' }).trigger('click');
    expect(wrapper.emitted('addToCart')).toBeTruthy();
    expect(wrapper.emitted('addToCart')[0]).toEqual([mockProduct]);
  });
});
```

### 10.3 Create Store Tests

```typescript
// apps/frontend/layers/shop/stores/shop.spec.ts

import { setActivePinia, createPinia } from 'pinia';
import { describe, it, expect, beforeEach } from 'vitest';
import { useShopStore } from './shop';

describe('ShopStore', () => {
  beforeEach(() => {
    setActivePinia(createPinia());
  });

  const mockProduct = {
    id: '1',
    name: 'Test Product',
    description: 'Test description',
    price: 99.99,
    imageUrl: '',
    category: 'test',
    inStock: true,
    createdAt: '2024-01-01',
    updatedAt: '2024-01-01',
  };

  describe('initial state', () => {
    it('has empty products', () => {
      const store = useShopStore();
      expect(store.products).toEqual([]);
    });

    it('has empty cart', () => {
      const store = useShopStore();
      expect(store.cartItems).toEqual([]);
    });

    it('is not loading', () => {
      const store = useShopStore();
      expect(store.isLoading).toBe(false);
    });
  });

  describe('cart actions', () => {
    it('adds product to cart', () => {
      const store = useShopStore();
      store.addToCart(mockProduct, 1);

      expect(store.cartItems).toHaveLength(1);
      expect(store.cartItems[0].product.id).toBe('1');
      expect(store.cartItems[0].quantity).toBe(1);
    });

    it('increments quantity for existing product', () => {
      const store = useShopStore();
      store.addToCart(mockProduct, 1);
      store.addToCart(mockProduct, 2);

      expect(store.cartItems).toHaveLength(1);
      expect(store.cartItems[0].quantity).toBe(3);
    });

    it('removes product from cart', () => {
      const store = useShopStore();
      store.addToCart(mockProduct, 1);
      store.removeFromCart('1');

      expect(store.cartItems).toHaveLength(0);
    });

    it('clears cart', () => {
      const store = useShopStore();
      store.addToCart(mockProduct, 1);
      store.clearCart();

      expect(store.cartItems).toHaveLength(0);
    });
  });

  describe('getters', () => {
    it('calculates cart total', () => {
      const store = useShopStore();
      store.addToCart(mockProduct, 2);

      expect(store.cartTotal).toBe(199.98);
    });

    it('counts cart items', () => {
      const store = useShopStore();
      store.addToCart(mockProduct, 3);

      expect(store.cartItemCount).toBe(3);
    });

    it('checks if product is in cart', () => {
      const store = useShopStore();
      store.addToCart(mockProduct, 1);

      expect(store.isInCart('1')).toBe(true);
      expect(store.isInCart('2')).toBe(false);
    });
  });
});
```

### 10.4 Run Tests

```bash
# Navigate to frontend directory
cd apps/frontend

# Run all tests
npm test

# Run shop layer tests only
npm test -- --filter layers/shop

# Run tests in watch mode
npm run test -- --watch

# Generate coverage report
npm run test:coverage
```

---

## Complete Example

### Final Layer Structure

```
apps/frontend/layers/shop/
├── components/
│   └── Shop/
│       ├── ProductCard.vue
│       ├── ProductCard.spec.ts
│       ├── Cart.vue
│       ├── CartItem.vue
│       └── Checkout.vue
├── composables/
│   ├── useShopApi.ts
│   └── useCart.ts
├── stores/
│   ├── shop.ts
│   └── shop.spec.ts
├── pages/
│   └── shop/
│       ├── index.vue
│       ├── cart.vue
│       ├── checkout.vue
│       └── [id].vue
├── types/
│   ├── IProduct.ts
│   ├── ICart.ts
│   ├── IOrder.ts
│   └── index.ts
├── nuxt.config.ts
└── README.md
```

---

## Best Practices

### Layer Organization

| Practice | Description |
|----------|-------------|
| **Single Responsibility** | Each layer has one clear business domain |
| **Minimal Dependencies** | Only depend on layers you need (usually just `base`) |
| **Consistent Naming** | Use layer prefix for all components |
| **Co-located Tests** | Place `.spec.ts` files next to source files |
| **README Documentation** | Every layer should have a README.md |

### When to Create a New Layer

**DO create a layer for:**

- New business domain (shop, blog, admin, dashboard)
- Self-contained feature with multiple components
- Feature that might be disabled/enabled in production
- Feature requiring its own routes, stores, and types

**DON'T create a layer for:**

- Single utility function (use base layer)
- Single component (add to appropriate existing layer)
- Cross-cutting concerns (use base layer)
- UI-only changes (use site layer)

### Component Best Practices

```vue
<!-- Good: Use CD components from base layer -->
<CDButton label="Save" color="primary" @click="save" />

<!-- Good: Use layer-prefixed components -->
<ShopProductCard :product="product" />

<!-- Good: Type your props -->
<script setup lang="ts">
interface Props {
  product: IProduct;
}
const props = defineProps<Props>();
</script>
```

### Composable Best Practices

```typescript
// Good: Return reactive values
export const useCart = () => {
  const store = useShopStore();

  // Computed for reactivity
  const cartTotal = computed(() => store.cartTotal);

  // Methods for actions
  const addToCart = (product: IProduct) => {
    store.addToCart(product);
  };

  return {
    cartTotal,
    addToCart,
  };
};
```

### Store Best Practices

```typescript
// Good: Type your state
interface ShopState {
  products: IProduct[];
  isLoading: boolean;
}

// Good: Use getters for derived state
getters: {
  cartTotal: (state) => state.items.reduce(/* ... */),
}

// Good: Enable persistence for cart
persist: {
  paths: ['cartItems'],
}
```

---

## Troubleshooting

### Common Issues

#### 1. Component Not Found

```
[Vue warn]: Failed to resolve component: ShopProductCard
```

**Solutions:**
1. Verify component is in `components/Shop/` directory
2. Check layer `nuxt.config.ts` has `pathPrefix: true`
3. Ensure layer is listed in main `nuxt.config.ts` extends
4. Restart dev server: `npm run dev`

#### 2. Composable Not Auto-Imported

```
ReferenceError: useCart is not defined
```

**Solutions:**
1. Verify composable is in `composables/` directory
2. Check it uses named export (not default)
3. Ensure layer config has `imports.dirs: ['composables']`
4. Restart dev server

#### 3. Store Not Found

```
Pinia store "shop" not found
```

**Solutions:**
1. Verify store is in `stores/` directory
2. Check store uses `defineStore('shop', ...)`
3. Ensure Pinia is configured in base layer
4. Restart dev server

#### 4. Types Not Found

```
Cannot find module '../types/IProduct'
```

**Solutions:**
1. Types require explicit import
2. Use: `import type { IProduct } from '../types/IProduct'`
3. Or create `types/index.ts` with exports

#### 5. Layer Dependencies Error

```
Cannot resolve layer dependency
```

**Solutions:**
1. Check layer order in main `nuxt.config.ts`
2. Ensure dependent layers come after their dependencies
3. Base layer must always be first
4. Check for circular dependencies

### Debug Commands

```bash
# Check layer registration
npx nuxi info

# Clear Nuxt cache
rm -rf .nuxt

# Check TypeScript
npx nuxi typecheck

# Rebuild
npm run build

# Start fresh dev server
npm run dev
```

---

## Related Documentation

- [Layers Architecture](../frontend/layers-architecture.md) - Complete layers guide
- [Frontend Architecture](../architecture/frontend.md) - Frontend overview
- [Components Guide](../frontend/components.md) - CD Components reference
- [State Management](../frontend/state-management.md) - Pinia patterns
- [Testing Guide](../frontend/testing.md) - Testing patterns

### External Resources

- [Nuxt Layers Documentation](https://nuxt.com/docs/getting-started/layers)
- [Authoring Nuxt Layers](https://nuxt.com/docs/guide/going-further/layers)
- [Modular Site Architecture with Nuxt Layers](https://davestewart.co.uk/blog/nuxt-layers/)
