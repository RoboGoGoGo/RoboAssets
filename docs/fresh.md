# Choosing whole produce

Choose a food in **Models**, then pick a variety. [Tomato](http://localhost:3019/?id=tomato), [apple](http://localhost:3019/?id=apple) and [persimmon](http://localhost:3019/?id=persimmon) are examples. The same 108 choices across 39 foods are available in Python. A kitchen offers the subset that fits the selected space.

```python
import roboassets as ra

key = ra.pick_variant("tomato", seed=8, slot="board", grasp_mm=(38, 54))
model = ra.load_variant("tomato", key)
info = ra.model_info("tomato", variant=key)
print(key, info["size_mm"], info["mass_g"], info["grip_points_mm"])
```

[Market produce](fresh-stock.md) · [Choose a specimen](#start-with-the-specimen) · [Save a kitchen](#generate-and-replay) · [Inspect individual foods](#individual-reviews) · [Check a release](#recheck-a-release)

![Twelve tomatoes, from cherry to beefsteak, rendered in a single camera frame](fresh.webp)

The front row runs from a 23 mm cherry to a 47 mm Roma. In the back row the
54 mm vine tomato, salad, fluted, striped and 93 mm beefsteak share one scale.

[Open the comparison in Studio](http://localhost:3019/kitchens/produce/?specimen=vine) to compare shapes at the same scale, inspect an individual fruit, filter for the gripper and download GLB or GGG. In a [furnished kitchen](http://localhost:3019/kitchens/?seed=706812&template=townhouse_bar&size=standard&stock=breakfast&density=tidy&household=87&placement=19&pick.tomato=roma), select **Model variants** → **Kitchen object** → **Fits this space**. Use **Find in kitchen** to see the contact with the board. **Fit view** returns to the room. Changing a variety preserves open doors and moving shelves. If one of several replacements fails to load, the room keeps the previous models. Use **Shuffle options** to see the placement ID used in a saved recipe and to [vary the kitchen with a seed](kitchen-swaps.md#shuffle-within-each-type).

Tap the fruit in the 3D view to change it directly. When you use **Find in kitchen**, the inspection camera follows changes in size and setback until you move the view manually. This leaves fixed observation cameras alone.

A placement ID identifies a place in the layout. Its installed asset determines which food belongs there. For example, the stock selector can put a pear at a placement called `apple`. A produce shuffle at that placement can change the pear variety and must keep it a pear. A named cultivar such as `granny_smith` narrows the choice further. The same ingredient can appear at several placements with independent choices.

Use [Swap an object](kitchen-swaps.md) to replace the installed model first. The Python equivalent is `swaps={"apple": "plum"}`. Use `ra.kitchen_options(**recipe)["tomato"]["specimens"]` to inspect all compatible tomato shapes, dimensions and estimated masses for one board.

## Start with the specimen

Compare [Roma](http://localhost:3019/kitchens/?seed=288208&stock=produce&density=cluttered&pick.tomato=roma&focus=tomato) and [vine](http://localhost:3019/kitchens/?seed=288208&stock=produce&density=cluttered&pick.tomato=vine&focus=tomato) on the same board. Only the pin for `tomato` changes. The second fruit, camera target and room layout stay in place.

The [Models inspector](http://localhost:3019/?id=tomato&variant=fluted) covers all 108 whole specimens. Select a thumbnail to inspect the skin, view contact points or try a guided grip. Each specimen is framed to fill its viewer. Use **Compare sizes** for true relative scale. [Select by type and dimensions in Python](object-types.md#choose-a-variant-without-a-scene) to work independently of a kitchen.

Open [a golden kiwi](http://localhost:3019/kitchens/produce/?specimen=gold_kiwi) and choose **View in sample kitchen**. The designer frames a compatible spot. To keep your existing kitchen, start from **Model variants**, choose a placement, open **Compare sizes in 3D**, then choose **Use in this kitchen**. When a choice only fits elsewhere the link opens a sample room. The 93 mm beefsteak exceeds the existing stock envelope and remains available for inspection and download.

```python
import json
from pathlib import Path
import roboassets as ra

recipe = json.loads(Path("examples/townhouse-market.json").read_text())
for item in ra.specimen_slots(recipe, "white_peach"):
    print(item["slot"], item["support"], item["model"])
edited = ra.swap_specimen(recipe, "white_peach", slot="apple")
assert edited["produce"]["tomato"] == recipe["produce"]["tomato"]
assert edited["swaps"]["apple"] == "peach"
```

Without a slot, the function prefers an existing match, then a place where the ingredient can stay the same. A missing fit raises a value error. Keep the returned recipe to reproduce the change.

## Check the shapes

![Generic fruit behind its alternatives in a shared camera view](market-fruit.webp)

[Compare all 34 additional specimens with the stock models](market-produce.md). The four sheets share scale within each image. The guide includes the reference photographs, proportions, remaining limitations and a [townhouse recipe](../examples/townhouse-market.json) with eight produce selections.

![Original fruit behind new specimens at the same scale](fresh-comparison.webp)

Both rows use the same camera, lighting and support plane. The back row contains the original catalog objects. The near row shows vine tomato, Gala apple, Bartlett pear, Eureka lemon, Persian lime, ruby plum and Hass avocado. [Compare the top views](fresh-comparison-top.webp) to see the tomato calyx, apple recess, pear neck, citrus ends, plum seam and pebbled avocado skin. All dimensions are estimates.

![Standard grocery bulbs behind seven whole alternatives](bulbs.webp)

The near row shows white and purple-striped garlic, a globe and a flattened red onion, then long, semi-long and round shallots. The back row shows the catalog originals. The cut necks and root stubs move with each bulb. They are visual details. Individual cloves do not detach.

Turn a bulb over in Models to inspect the root plate. The 146 short roots across the seven bulbs start inside the bulb and finish below the skin. A [geometry test](../tests/test_fresh.py) checks both ends against each camera mesh and verifies clearance above the counter.

## Generate and replay

```python
import json
import roboassets as ra

recipe = ra.kitchen_recipe(
    706812, template="townhouse_bar", size="standard", stock="breakfast",
    density="tidy", household=87, placement=19, produce=True,
)
assert recipe["produce"]["tomato"] == "vine"
recipe["produce"]["tomato"] = "roma"
room = ra.kitchen(**recipe)
assert room.recipe() == recipe
saved = json.dumps(room.recipe())
assert ra.kitchen(**json.loads(saved)).places == room.places
```

* Studio samples whole produce by default. Its URL and **Save recipe** preserve the choices. A stale URL pin outside the new stock is ignored in the designer. A Python recipe with an unknown, oversized or mismatched pin raises `ValueError`.
* In Python, `produce=True` chooses from the specimens that fit inside each installed object's footprint and height. Choices preserve the bottom support, placement origin, yaw, carrier and inventory ID. Passing a mapping directly replaces only the named placements. Edit the resolved recipe to keep the other choices.
* Omit `produce` to retain the original catalog geometry. Older saved recipes have this behavior. For exact reproduction keep the RoboAssets revision with the resolved keys, or use `ra.save_layout(path, "kitchen", room.places)` and retain the corresponding reader. The layout references each native variant by content hash, even for two `tomato` instances.
* `python examples/generate_kitchens.py out --balanced --count 150 --produce` emits a recipe per layout. Use `--format zip` for native objects or `--format glb` for visuals. Replay a saved Studio file with `python examples/generate_kitchens.py replay --recipe saved.json --format zip`.

## Choose a target for a task

```python
limits = dict(state="whole", max_size_mm=(56, 57, 64),
              grasp_mm=(38, 54), max_mass_g=85, color="red")
options = ra.alternatives("tomato", **limits)
assert {s.key for s in options} == {"baby_roma", "campari", "roma", "vine"}
sample = ra.pick_specimen("tomato", 302, slot="pick", key="roma", **limits)
model = sample.build(as_name="salad_tomato")
placed = ra.Place("pick", model)
print(sample.metadata(), placed.interaction_points())
```

Omit `key` for deterministic sampling. The optional `shape` filter uses the profile names in the [machine-readable index](../studio/data/produce.json). The API returns an empty tuple for unsupported foods or states. Picking from an empty set or pinning a choice outside the limits fails. A sliced tomato, a tin of tomatoes and a whole tomato have different uses. Slot fit alone cannot establish reachability, grasp stability or a safe release into a bowl.

Dimensions and grip coordinates in the index are millimetres, mass is in grams, and Python model coordinates and masses use metres and kilograms. Width is the nominal opposing finger span. Height includes the stem. The two side sites are on the widest ring. Round specimens use a filled 16-sided radial profile. For asymmetric produce, the contact shape follows a series of offset elliptical sections through the body. These can form several convex pieces along a bend. Use `size_mm` for clearance and `grip_width_mm` for jaw travel. The dimples, ribs and stalk detail are visual. Stalks cannot support a grasp. The GLB includes a procedural color texture, roughness and a tangent-space normal map. Studio adds a soft contact shadow at the support plane. No scan, wet friction measurement, elastic deformation, cutting, bruising or liquid absorption is included.

![Orchard lime from the wrist camera, with smooth shading at left and filtered peel detail at right](produce-relief.png)

This historical normal-map comparison uses an earlier lime skin and the same 1920 × 1080 wrist pose in both crops (seed 47071). Both use the same triangles, color and roughness. On the right, [RoboGraphics](https://github.com/RoboGoGoGo/RoboGraphics/tree/d9ad9bc03f0de39d2902ebd693b5965fbe1d859d) also uses the GLB's tangent-space normal map. It filters the fine detail as the fruit gets farther from the camera. The shading changes in RGB while depth, instance labels and geometric normals stay identical. Cameras without `rg.Mesh.supports_normal_maps` keep the shading shown on the left. These are comparison renders of a saved pose. Earlier recordings keep their original pixels.

Each of the twelve tomato models has a 32-sided contact hull. This reduces the maximum radial error of a circular cross section on the largest specimen from 0.89 mm to 0.224 mm. The [tongs transfer tests](locking-tongs.md) report the remaining differences between contact geometry and visible skin. Earlier GGG files retain their 16-sided hulls when loaded.

The JSON schema for a keyed model or a filled multi-ring contour is `roboassets/8`. The reader checks the installed key against the appearance, physical dimensions, mass, contact hull and grasp sites. Existing models retain their serialization. GGG stores the native model and the key. A GLB carries the detailed visual mesh. Other exchange formats may simplify the contour into solid bands.

## Check the support surface

![Vine tomato, ruby plum and Bartlett pear at the same scale on the kitchen board](produce-board.webp)

The kitchen `cutting_board` has a continuous top at 19 mm. Its rounded edge, four glued strips and end grain follow the [J.K. Adams reversible maple prep board](https://www.jkadams.com/products/small-maple-reversible-prep-board-12x8). This is a related design reference. The simulated board retains the existing 316 × 204 × 19 mm envelope and estimated 590 g mass. The reference measures 12 × 8 × ¾ inches. Both sides are flat and the L1 contact model approximates the bevel with three convex sections. An explicit custom finish replaces the maple. The surface supports rigid placement and grasping. Cutting and deformation are outside this simulation.

## Individual reviews

Expand a group for its Studio link, comparison and reference notes. See [the market produce guide](market-produce.md) for 17 foods, including mushrooms, squash, melons and persimmons. [Market stock](fresh-stock.md) covers the additional whole ingredients.

<details>
<summary>Tomato</summary>

The [twelve inspection records](reviews/tomatoes.csv) give each tomato's estimated size, mass, grip span, grip height and volume. Each row includes the hashes of both downloads and both previews. The [photo index](reviews/tomato-photos.csv) identifies the reference materials. The [greenhouse comparison chart](https://www.johnnyseeds.com/on/demandware.static/-/Library-Sites-JSSSharedLibrary/default/dw1e4b4f63/assets/information/tomatoes-greenhouse-comparison-chart.pdf) informed the folded calyx and shoulder variation. The [plum tomato reference](https://www.johnnyseeds.com/vegetables/tomatoes/paste-tomatoes/granadero-organic-f1-tomato-seed-2584G.51.html) shows the softer highlights and deep red skin of a ripe tomato. All surfaces are procedural. The photos remain with their publishers.

The twelve updated GLBs and camera surfaces share the original native dimensions, contact hulls, masses, grip points and GGG bytes. To reproduce older pixels, keep the matching renderer and asset revisions. Each exported shell was checked for closed geometry and outward winding. The visible fruit body differs from its convex collision volume by less than 10%. The collider fills the deepest grooves and excludes the stem.

The 85 mm guided lift held and released eleven varieties at 80 mm lift. It blocked the 93 mm beefsteak. This is a friction and span check at two known sites. A robot still needs room to approach, ground clearance for the pads and an appropriate force for the fruit.

</details>

<details>
<summary>Apple</summary>

![Small red, striped Gala, Granny Smith and golden apples on a common support plane](reviews/apple.webp)

Open [Apple in Models](http://localhost:3019/?id=apple) to compare the four skins. The row shows estimated diameters of 61, 69, 76 and 73 mm from left to right. The [small red](http://localhost:3019/?id=apple&variant=lunch_apple) has a darker blush and a lobed base. The [Gala](http://localhost:3019/?id=apple&variant=gala) has broken stripes. The [Granny Smith](http://localhost:3019/?id=apple&variant=green_apple) has pale lenticels and the [golden apple](http://localhost:3019/?id=apple&variant=orchard) has dark freckles. Tilt the fruit to inspect the blossom end.

The references include Washington Apple Commission photos of [Red Delicious](https://waapple.org/varieties/red-delicious/), [Gala](https://waapple.org/varieties/gala/), [Granny Smith](https://waapple.org/varieties/granny-smith/) and [Golden Delicious](https://waapple.org/varieties/golden-delicious/). The small red and golden models use those cultivars as family references. The geometry and maps are procedural. The cut interiors visible in some comparison photos are omitted.

The [review records](reviews/varieties.csv) link individual keys to [photo identities](reviews/variety-photos.csv) and include file digests, volume and grip results. The four visible apple bodies occupy 93–99% of their convex envelopes. All four held and released in the 85 mm guided test. Their original GGG files are unchanged. The stalk and dry blossom remnant are visual details.

</details>

<details>
<summary>Pear</summary>

![Red Bartlett, yellow Bartlett and Conference pears at the same scale](reviews/pear.webp)

[Inspect the three pears](http://localhost:3019/?id=pear). Each neck bends toward a different stalk socket. The red and yellow Bartletts have a rounded belly and isolated brown lenticels. The Conference pear has a slimmer taper and an irregular skirt of rough, russet skin. The references are [Red Bartlett](https://usapears.org/red-bartlett/), [Bartlett](https://usapears.org/bartlett/) and [Conference](https://thegreengrocer.co.uk/product/conference-pear/). The dimensions are representative estimates. All three retain their original support, grip points and mass. The contact hull follows the upright envelope and smooths over the bent neck.

</details>

<details>
<summary>Lemon</summary>

![Eureka, Lisbon and Meyer lemons on the same plane](reviews/lemon.webp)

[Inspect the three lemons](http://localhost:3019/?id=lemon). The broader [Eureka](https://citrusvariety.ucr.edu/crc3496) has a short rounded tip. The longer [Lisbon](https://citrusvariety.ucr.edu/crc3501) has a more pronounced point that leans off the central axis. The round [Meyer](https://citrusvariety.ucr.edu/crc3737) has warmer skin with finer oil glands. Each stands on its stem end to preserve the original support and grip. The uneven peel and small blossom scar are surface details. The visible volumes are within 2% of the native hulls, and all three held and released in the guided 85 mm lift.

</details>

<details>
<summary>Lime</summary>

![Key, Persian and small green limes at the same scale](reviews/lime.webp)

[Compare the limes](http://localhost:3019/?id=lime). The 42 mm [Key lime](https://citrusvariety.ucr.edu/crc1710) is nearly round and turning yellow. The 51 mm [Persian lime](https://citrusvariety.ucr.edu/crc3772) has a longer profile with a low projecting point. The 47 mm [Tahiti type](https://citrusvariety.ucr.edu/crc391) represents a second, smaller fruit in that same group. It has a fuller stem end and a brighter green cheek. The three keep their original collision envelopes. The fuller cheek accounts for most of the small lime’s 4% extra visible volume.

</details>

<details>
<summary>Plum</summary>

![European prune plum, black plum and red plum on a single plane](reviews/plum.webp)

[Inspect all three](http://localhost:3019/?id=plum). The elongated [prune](https://www.specialtyproduce.com/produce/Italian_Prune_Plums_7483.php) has a blue wax layer with rubbed patches. The [black plum](https://specialtyproduce.com/produce/plums/black_splendor_12273.php) has a dry stem socket. On the [red plum](https://thegreengrocer.co.uk/product/red-plums/) the two cheeks fall away from a short cut stalk on different slopes. The ripeness, film thickness and stalk cuts are representative. The native grip ring and the original GGG files are unchanged.

</details>

<details>
<summary>Avocado</summary>

![Hass and Fuerte avocado skins and necks at a common scale](reviews/avocado.webp)

[Compare the two avocados](http://localhost:3019/?id=avocado). The darker, broad Hass has patches of coarse pebbled peel and a short neck. The Fuerte tapers towards a bent green neck with a smaller grain and yellow speckles. Both have a tilted cork scar. The [UC Riverside variety collection](https://avocado.ucr.edu/variety-list) and [California Avocado Commission](https://californiaavocado.com/avocado101/avocado-varieties/) supplied visual references for the whole fruit. There is no cut interior. Each smooth contact hull is slightly fuller than the rendered fruit.

</details>

<details>
<summary>Garlic</summary>

![White hardneck garlic beside a smaller purple-striped bulb](reviews/garlic.webp)

[Inspect both bulbs](http://localhost:3019/?id=garlic). The [white hardneck](https://www.johnnyseeds.com/vegetables/garlic/german-extra-hardy-certified-naturally-grown-garlic-bulbs-3535CNG.html) has six broad lobes. The [purple stripe](https://territorialseed.com/products/persian-star-garlic) has nine slimmer lobes beneath its streaked wrapper. Each cut neck leans differently. The fine dry stubs curve under the basal plate and stay above the support plane. Both bulbs move as single rigid objects. The grip encloses the wrapper, and cloves stay attached.

</details>

<details>
<summary>Red onion</summary>

![Globe and flattened red onions in one frame](reviews/red_onion.webp)

[Inspect the red onions](http://localhost:3019/?id=red_onion). The [round storage type](https://www.johnnyseeds.com/vegetables/onions/full-size-onions/redwing-f1-onion-seed-2137.54.html) has a copper-red tunic and a short upright neck. The [flatter bulb](https://www.neseed.com/products/red-creole-onion-seeds) has a wider, cooler purple shoulder and a neck that bends to one side. The cut rims have an inner wall and a recessed center. Fine dry root stubs sit beneath the basal plate. The onion and its wrapper move together.

</details>

<details>
<summary>Shallot</summary>

![Long rose, copper and round yellow shallots at a shared scale](reviews/shallot.webp)

[Inspect three shallots](http://localhost:3019/?id=shallot). The [long rose bulb](https://www.johnnyseeds.com/vegetables/shallots/conservor-f1-shallot-seed-2703.html) has a pale base, a pinched cheek and a taller folded neck. The [copper bulb](https://www.bejo.com/shallot/ambition) has a wider teardrop shape. The [small golden bulb](https://premierseedsdirect.com/product/shallots-sets-golden-gourmet/) has the shortest neck and a low round shoulder. The cut necks and stubs are part of each rigid model.

</details>

## Evidence and scope

The 108 specimens across 39 foods are variations. They add zero catalog design IDs. Their dimensions, mass, color, dry friction coefficient of 0.55 and surface roughness are **estimates**. Measurements below are family references. They do not identify or certify an individual specimen. Some models intentionally lie outside a study's sample range. Source photographs were used for visual comparison only.

| Food and keys | Reference for scale | Visual comparison and remaining limitations |
| --- | --- | --- |
| Tomato · `cherry`, `grape`, `honey`, `campari`, `cocoa` | [Size classes in Table 1](https://www.frontiersin.org/journals/plant-science/articles/10.3389/fpls.2014.00625/full) | Compare [greenhouse cultivars](https://www.johnnyseeds.com/on/demandware.static/-/Library-Sites-JSSSharedLibrary/default/dw1e4b4f63/assets/information/tomatoes-greenhouse-comparison-chart.pdf). The cherry is round, the grape is longer, and the three cocktail tomatoes share a profile. Color and rib depth vary. |
| Tomato · `baby_roma`, `roma`, `vine`, `salad` | [Processing tomato dimensions](https://krishikosh.egranth.ac.in/server/api/core/bitstreams/e259499b-158a-45a5-b1e6-39de33d01b2f/content#page=46) | [Plum tomato](https://www.johnnyseeds.com/vegetables/tomatoes/paste-tomatoes/granadero-organic-f1-tomato-seed-2584G.51.html) and [San Marzano](https://commons.wikimedia.org/wiki/File:TomateSanMarzano.jpg). The Romas share a tapered profile with a stem scar. The others have lower shoulders and a calyx. |
| Tomato · `fluted`, `sunrise`, `beefsteak` | [Large-fruited classes](https://www.frontiersin.org/journals/plant-science/articles/10.3389/fpls.2014.00625/full) | Compare the ribbed, striped and pink fruit in the greenhouse chart. Fluting and color breaks are procedural. The 93 mm specimen is excluded from the normal tomato board slot. |
| Apple · `lunch_apple`, `gala`, `green_apple`, `orchard` | [Apple diameters](https://www.international-agrophysics.org/pdf-106395-37244?filename=Physical+and+chemical.pdf#page=2) | [Gala](https://commons.wikimedia.org/wiki/File:Royal_Gala_apples_-_whole_and_halved.jpg) and [Granny Smith](https://commons.wikimedia.org/wiki/File:Granny_smith_and_cross_section.jpg). Two shoulder profiles, a recessed stalk and skin speckling. |
| Pear · `red_pear`, `bartlett`, `long_pear` | [ICAR pear dimensions and mass](https://icarcith.easio.in/DownloadAttachments/Annual_Report_2016-1704463280.pdf#page=18) | [Williams pears](https://commons.wikimedia.org/wiki/File:Poires_williams_Vertes_et_Rouges_Savoie.jpg). Two nominal profiles, three visible neck bends. |
| Lemon · `eureka`, `lisbon`, `meyer` | [Lemon mass and polar diameter](https://www.iris.unict.it/retrieve/77e04ac0-0c66-4fd1-b672-585cabd1fd51/horticulturae-09-01186-v2.pdf#page=9) | [Lemon fruit](https://commons.wikimedia.org/wiki/File:P1030323.JPG). Blunt, pointed and rounded ends. The models stand on one end. |
| Lime · `key_lime`, `persian`, `orchard_lime` | [Key lime dimensions](https://or.niscpr.res.in/index.php/JSIR/article/download/3182/1686#page=3) | [Lime reference](https://commons.wikimedia.org/wiki/File:Lime_Blossom.jpg). A small nearly spherical lime and two oval sizes. Rind oil pores use texture detail. |
| Plum · `prune`, `black_plum`, `ruby_plum` | [Plum mass comparison](https://www.food.actapol.net/pub/2_4_2008.pdf#page=4) | [Whole and cut plum](https://commons.wikimedia.org/wiki/File:Plums_African_Rose_-_whole%2C_halved_and_slice.jpg). The prune plum is longer. The red and black plums share a contact profile. The visible seam, cheeks and amount of bloom differ. |
| Avocado · `hass`, `fuerte` | [Length, diameter and mass by cultivar](https://iopscience.iop.org/article/10.1088/2515-7620/ac81a4/meta) | [Hass fruit](https://commons.wikimedia.org/wiki/File:Avocado_Hass_-_single_and_halved.jpg). Different necks and skin colors. Pebbling is approximate. |
| Garlic · `white_garlic`, `purple_stripe` | [Bulb morphometry in Slovenia](https://dirros.openscience.si/Dokument.php?id=31442&lang=slv#page=1) | [Pale hardneck](https://www.johnnyseeds.com/vegetables/garlic/german-extra-hardy-certified-naturally-grown-garlic-bulbs-3535CNG.html) and [purple stripes](https://www.johnnyseeds.com/vegetables/garlic/chesnok-red-certified-naturally-grown-garlic-bulbs-3536.html) informed the shoulder grooves and streaks. The outer tunic covers one rigid volume. |
| Red onion · `red_globe`, `red_flat` | [Table 2, Kapıdağ red onions](https://dergipark.org.tr/tr/download/article-file/4786242#page=4) | Compare [dry red skin and cut neck](https://www.johnnyseeds.com/vegetables/onions/full-size-onions/redwing-f1-onion-seed-2137.53.html). The shorter, wider onion extends beyond the study's shape range. |
| Shallot · `long_shallot`, `copper_shallot`, `button_shallot` | [Bulb sizes by variety in Table 2](https://onlinelibrary.wiley.com/doi/10.1155/sci5/8328535) | [OECD long, semi-long and round examples](https://www.oecd.org/content/dam/oecd/en/publications/reports/2014/12/shallots_g1g42638/9789264213265-en-fr.pdf#page=39) and [elongated reddish skin](https://www.johnnyseeds.com/vegetables/shallots/conservor-f1-shallot-seed-2703.html) inform the silhouette and neck direction. Trimming and size vary. |

## Recheck a release

The reviewed set has 108 native models, 108 visual downloads, 216 thumbnails and 209 distinct reference files. The 85 mm guided grip lifted and released 93 specimens. 15 exceeded its opening and completed the same 80 mm lift with a 10 mm margin over the specimen width. A guided lift checks the declared contacts and friction. It cannot establish approach clearance or predict damage to real fruit.

For a single family, start from an existing release and use the same food name in both commands.

```sh
python examples/export_fresh.py --food red_onion
python examples/render_fresh.py --food red_onion --review-dir build/red-onion-review
python -m pytest -q tests/test_fresh.py
```

The exporter verifies the metadata and hashes of unrelated downloads and preserves their exact files and order. The renderer updates the selected previews and the comparison images that contain them. The optional review directory gets two extra registered views per key, from behind and below. Inspect those views alongside the source photos and check the review records in [tomatoes](reviews/tomatoes.csv), [other varieties](reviews/varieties.csv), [market produce](reviews/market-produce.csv) or [stock models](reviews/fresh-stock.csv). The release tests compare those records to the actual downloads and thumbnails. They also check the visible mesh against its named support and grip points in all 107 compatible Studio placements.

Run `python examples/export_fresh.py` to export typed metadata, sizes and SHA-256 digests for each GLB and GGG. Run `python examples/render_fresh.py` with RoboGraphics for front-quarter and high-angle comparisons. Both paths render the same asset and camera. The check compares masks and mean pixel difference. Inspect the two [preview images per key](../studio/public/produce) alongside the references. The automated check establishes renderer agreement only.

Run `python -m pytest tests/test_fresh.py tests/test_kitchen_design.py` for native round trips, support, contact geometry and room clearances. In `studio`, run `node --experimental-strip-types --test tests/produce.test.mjs tests/kitchen.test.mjs` for deterministic placement, download hashes and room controls.
