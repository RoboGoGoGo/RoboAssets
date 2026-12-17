# RoboAssets Studio

Browse the released [RoboAssets](../README.md) collection, inspect its geometry and choose models for a robot workspace. Studio runs as a Next.js application in development and exports a static site for hosting.

[![Model gallery with categories, search and bookmarks](../docs/studio-library.png)](../docs/studio-library.png)

## Run locally

Use Node.js 22.13 or later and npm. Run `make run` in RoboAssets or `make roboassets/run` from the micro-repo root. Make installs the locked dependencies on the first run. You can change ports with `PORT=3020`. Stop the foreground server with Ctrl+C. Use `make help` or `make roboassets/help` for the full command list.

To run without Make, start in the RoboAssets checkout and use

```sh
cd studio
npm ci
npm run dev
```

Open [127.0.0.1:3019](http://127.0.0.1:3019). JavaScript is required. If WebGL 2 is unavailable, the gallery, static previews, configurator and file downloads still work. All fonts, images and models are served locally.

## Inspect a workspace

- Press `/` or `Ctrl/Cmd K` to search the current section. Try `RA101`, `truck chassis`, `740 mm` or `cnc mill`. Use **Filters** for family, motion, materials, mechanisms, actions, size or setting. The list view shows width, depth and height at rest in millimetres.
- Use **Compare** on a model or in the library to [line up models at the same scale](http://127.0.0.1:3019/?compare=golf_ball,table_tennis_ball). Add up to four and choose front, side or top for orthographic projections on a common grid. You can share the comparison and download the models together. Without WebGL, Studio displays measured outlines.
- In [Neighborhood market](http://127.0.0.1:3019/?id=neighborhood_market&instance=corn_flakes_2), select an object in the view or the searchable placement list. **Focus selection** frames it, **Isolate selection** hides its neighbors and **Open model** opens the original asset. Share the room with its selected placement or use the breadcrumb to return from an individual object.
- Drag to orbit, scroll or pinch to zoom, and right-drag or use two fingers to pan. Focus the canvas and use the arrow keys to orbit, `+` and `-` to zoom and `R` to reset. Use the camera menu for front, back, side, top and bottom views. The scale bar is approximate at the orbit centre.
- Try [a truck](http://127.0.0.1:3019/?id=cabover_drop_side) or [a sliding guide](http://127.0.0.1:3019/?id=twin_way_idler). Each selection keeps the other components and resolves to an existing model ID. **Share** copies the current asset or placement link. Search, filters and page numbers are preserved in the address bar.
- Use [the refrigerator](http://127.0.0.1:3019/?id=refrigerator) to check hinge clearance. Switch to collision shapes to inspect contact geometry and select parts for link and friction information. Interaction markers follow the native links. The coordinates in the inspector are the original Z-up positions at rest.
- Use the bookmark on a card or **Save** on a detail page. **Saved** stores IDs in this browser on this origin. Download a collection as a ZIP with attribution, the layout files and a single copy of each referenced model.

[![Neighborhood market with a selected product and its placement coordinates](../docs/studio-market.png)](../docs/studio-market.png)

## Interpret the files

GLB files contain Y-up visual geometry at rest in metres. Individual GGG files contain self-contained native definitions. Layout JSON uses Z up, metres and radians. All downloads preserve the source bytes. **Downloads** includes the five release archives, sizes and SHA-256 checksums. **Use in Python** provides the call for the current ID.

The viewer previews rigid joint motion and couples paired mechanisms. It does not run collision detection, dynamics, actuators or latch logic. Exploded views separate geometry for inspection. Gallery images are framed individually, and configurable cases are pictured open to show the interior. Preview positions, camera settings and exploded offsets do not change exported models.

## Build and validate

In RoboAssets, `make check` runs formatting, type, catalog and geometry checks. Use `make build` for the static export, `make preview` to build and serve it, or `make browser-test` to build and run integration tests. From the micro-repo root, prefix any target with `roboassets/`.

The equivalent npm commands run in `studio/` are

```sh
npm run format:check
npm run typecheck
npm test
npm run build
npm run test:browser
npm start
```

The browser suite uses local Chromium through Playwright. Install it once with `npx playwright install chromium` or supply `CHROMIUM_PATH` pointing to an existing executable. Run the suite after building. It serves `out/` on a temporary loopback port and tests navigation, mobile touch input, WebGL rendering, controls, exact file bytes, offline requests, accessibility and fallback behavior. Screenshots go to `test-results/`. The static preview command `npm start` uses port 3019 by default and accepts `PORT`. Stop the dev server first if it uses that port.

To deploy, serve the contents of `out/` at the root of a static HTTP origin. The application uses query links on `/`. The server should preserve query strings, serve the index at `/catalog/index.gz` and keep the original file paths. Models and archives are fetched on demand. A Python installation, API server and database are unnecessary. For a single file you can open directly from disk, use the [offline browser](../browser/README.md).

## Release inputs

`npm run prepare:catalog` reads the release version in `../pyproject.toml` and extracts the embedded records from the matching [offline browser export](../examples/export_browser.py). It validates GLB nodes and placement references, derives mechanism filters from real joints, and writes a compressed search index, per-entry data and previews, archive downloads and license notices under the ignored `public/catalog/` directory. Both development and production builds run this step. Keep release archives in `../docs/` synchronized with the Python sources.

The checked-in `studio-previews-<version>.zip` contains WebP renders of the released GLBs and a digest of the browser archive. To generate previews for a new release, prepare the catalog, run `npm run previews`, then run `npm run prepare:catalog` again. The first pass can use the offline thumbnails if there is no studio preview archive for that version. If replacing an existing release archive, move its old preview ZIP aside before regeneration to avoid a mismatched digest. The renderer uses Playwright and the same Three.js lighting as the viewer. It caches finished renders under `generated/` and can resume interrupted runs.

The release data, previews and screenshots use the repository’s [content license](../LICENSE-CONTENT). Original application code uses the [software license](../LICENSE). Third-party notices are included in the static build.
