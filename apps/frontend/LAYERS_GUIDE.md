# Guide: Creating and Integrating a New Nuxt Layer

## 1. Creating a new layer

``` bash
npx nuxi layer <layer-name>
```

## 2. Move to `layers/`

``` bash
mkdir -p layers
mv blog layers/blog
```

## 3. Integration in `nuxt.config.ts`

``` ts
export default defineNuxtConfig({
  extends: [
    './layers/base',
    './layers/site',
    './layers/blog',
  ]
})
```

## 4. Internal layer configuration

``` ts
export default defineNuxtConfig({
  components: { dirs: [{ path: 'components', pathPrefix: true }] },
})
```

## 5. Recommended architecture

    layers/
      base/
      site/
      blog/
      admin/
      shop/

## 6. Recommended aliases

``` ts
alias: {
  '#blog': resolve(__dirname, 'layers/blog'),
  '#base': resolve(__dirname, 'layers/base'),
}
```

## 7. Testing the layer

``` bash
npx nuxi dev
```

## 8. Removing a layer

-   Remove from `extends`
-   Delete the folder
