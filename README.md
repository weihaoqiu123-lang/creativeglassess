# Creative Glasses

Creative Glasses is an eyewear design prototype. The homepage features the BTC / 200K shield, an interactive fitting bench with four interchangeable right temples, an English film about the quick-release mechanism, and a six-frame collection with a 3D configurator.

## Run the website

Use Node.js 22 or later.

```sh
npm ci
npm run dev
```

Open [http://localhost:3000](http://localhost:3000). The preview runs without environment variables. To add a contact link, copy `apps/web/.env.example` to `apps/web/.env.local` and set `NEXT_PUBLIC_CONTACT_URL`.

Use `npm test` to run the website's tests. For a production build, run `npm run build` followed by `npm start`.

## Project files

- [Homepage and components](apps/web) contain the website source. The files in `apps/web/public` include the film, product images, and 3D models.
- [English product film](apps/web/public/collection/btc-200k/product-en.mp4), [editable subtitles](assets/design/btc-200k-product-en.srt), and [film storyboard](docs/design/BTC-200K-EN-PRODUCT-FILM.md) describe and show the swap.
- [Blender scene](assets/render/blender/out/btc-200k-product-en/btc-200k-product.blend), [CAD source](assets/cad), and [render scripts](assets/render/blender) contain the editable eyewear and film work.
- [Design plan](docs/design/MODULAR_EYEWEAR_LAUNCH_PLAN.md) records the modular interface and homepage direction.
