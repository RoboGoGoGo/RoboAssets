# Offline viewer

[Download the browser](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/main/docs/browser-0.21.0.zip), extract the archive, and open `RoboAssets.html` with a WebGL 2 browser. The HTML includes Three.js, fflate, previews, metadata and model data. It works from a local file without a server. Use About & license for attribution.

Browse one result per design. Search for `Sandstone citadel 203 mm` for an exact preset or choose **Width** to change the preview and downloads. For an intermediate width, search for `Sandstone citadel 191 mm`. The nearest preset stays visible and **Use in Python** provides code to build the requested size in your environment.

To build from the repository root, install the package with the exchange extra and make RoboGraphics available for rendering scene thumbnails. The build uses the matching versions of the default and alternate GLB archives, the two scene archives and the rendered catalog sheets in `docs/`. Regenerate these first when changing the library. Each family sheet follows the default IDs in `ra.designs(family=family)` order.

```sh
python examples/export_glb.py docs/visuals-0.21.0.zip --subset designs
python examples/export_glb.py docs/sizes-0.21.0.zip --subset alternates
npm --prefix browser ci
npm --prefix browser run build
python examples/export_browser.py
python -m pytest -q tests/test_browser.py
```

The GLB exporter creates new files and refuses to overwrite an existing ZIP. Move previous builds aside before regenerating them. Omit `--subset` to generate a single local archive containing all presets. The browser stores repeated glTF buffers once and reconstructs the selected GLB on demand. Small files share compressed pages of up to 128 KiB. The room models also draw on the `refrigerators`, `studio200` and `home200` archives. The download test checks every file byte for byte.

The exporter writes a local cache at `build/library.json`. For viewer-only changes, rebuild the JavaScript and run `python -c 'from examples.export_browser import bundle; bundle()'` with the cache in place. The package version must match the cache.

## Interaction checks

- Search for `assembly vise`, change its width and move the clamp. Download the GLB to check the rest pose. Search for `accounting calculator` to inspect printed keys.
- Open the home kitchen and select **Open refrigerator** and **Open cabinets**. Select the frying pan in the room contents to inspect it separately.
- Open the turning cell and step through **Insert**, **Tilt** and **Clamp**. Select the polar loading robot for the independent arm and hand presets.
- Search for `precision tweezers`, try **Wire** and **Relay** and download the joint tree with **Robot URDF**. The [Studio configurator](../studio/README.md) also lets you fit the hand to an arm.
- Open the terrain lab, try **Tripod A** and **Step up**, and choose **Start** to return to the six-foot stance. The robot appears first in the object list with a green outline.
- Select the survey hexapod, preview a pose and save **Robot URDF**. The articulated robot files use primitive geometry. GLB and GGG keep the neutral assembly.
- Open the extracted HTML in an offline browser. Orbit the guest suite, toggle the grid and reset the view.
- Search for `RA101` and check the corn flakes label. Open the neighborhood market, inspect the checkout belt and return to the market.
- Search for `cabover drop side` and switch the chassis and cargo body.
- Select a bedside lamp and return to the suite. Save the layout JSON and GLB.
- Search for `cnc mill`. Move the feed to 45 mm. Check the refrigerator hinge and download the original native model.
- Search for `twin way idler`. Switch the rail profile and carriage. The selected ID, visual and downloads should change together.
- Repeat with a narrow viewport and check that the scene members can scroll horizontally.

The viewer uses catalog metadata for text matching. Joint sliders operate on the visual meshes of individual models. They illustrate independent travel limits without simulating collisions, gravity or controllers.
