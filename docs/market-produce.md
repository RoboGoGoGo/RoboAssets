# Whole produce at kitchen scale

[Open the stocked kitchen](http://localhost:3019/kitchens/?seed=706812&template=townhouse_bar&size=standard&stock=breakfast&density=tidy&household=87&placement=19&fronts=white_oak&uppers=white_oak&counter=quartz&floor=limestone&tile=mist&hardware=black&appliances=graphite&swap.apple=kiwi&pick.apple=gold_kiwi&pick.tomato=roma&swap.soup_tin=lentil_soup_tin&swap.drawers__drawer_2_bottom__m124_m80=dinner_fork&swap.pbr_frying_pan=pbr_steel_wok&swap.pbr_steel_wok=pbr_klippfisk_saucepan&swap.pbr_cast_iron_skillet=pbr_vardagen_casserole&swap.drawers__drawer_1_bottom__m86_0=pbr_silicone_spatula&swap.shallot=chestnut_mushroom&pick.shallot=brown_cap&pick.apple_2=ueno&pick.shallot_2=white_tip) or load [the same recipe](../examples/townhouse-market.json) in Python. In **Fresh produce**, select a kitchen object and use **Find in kitchen**. A gold kiwi sits on the bottom refrigerator shelf, an open chestnut mushroom on a counter and a Roma tomato on the board. In **Swap an object** a single change can also replace the stock model, such as kiwi with peach.

The [full catalog](../studio/data/produce.json) has 71 whole specimens across 27 foods. The 34 choices here cover 17 additional foods. All 25 stock models in the `produce` family and all four in `fresh_produce` now have a compatible specimen. A named cultivar can have just one eligible specimen. The separate `market_food` collection includes items such as broccoli and bananas with their own shapes and handling constraints.

```python
from pathlib import Path
import json
import roboassets as ra

recipe = json.loads(Path("examples/townhouse-market.json").read_text())
info = ra.kitchen_options(**recipe)
print(info["apple"]["installed"])  # kiwi
print([s["key"] for s in info["apple"]["specimens"]])

# Find compatible placements before choosing the fridge shelf.
print(ra.specimen_slots(recipe, "white_peach"))
changed = ra.swap_specimen(recipe, "white_peach", slot="apple")
assert changed["produce"]["tomato"] == "roma"
room = ra.kitchen(**changed)
assert room.recipe() == changed
```

Use `produce=True` to sample instead of providing the keys. Keep the resolved recipe and the asset revision for replay. A slot is named for its original position and may hold a different ingredient. Kitchen swaps do not automatically qualify new task targets. See [filtering by grip and mass](fresh.md#choose-a-target-for-a-task) and [kitchen fit checks](kitchen-swaps.md#what-fit-means).

## Compare original and replacement

Each photo uses a fixed camera, common lighting and one support plane. The first three photos show the original grocery models in the back row and both alternatives in front. Compare sizes within each photo. The dimensions below are estimated **diameter × total height** in millimetres, including any tip above the body.

### Citrus, cantaloupes and pomegranates

![Original citrus, melon and pomegranate behind two complete rows of replacements](market-citrus.webp)

| Ingredient | Middle row | Front row | Reference and visual cues |
| --- | --- | --- | --- |
| Juicing orange | `valencia` 62 × 67 | `salustiana` 67 × 64 | [Valencia](https://citrusvariety.ucr.edu/crc3031) and [Salustiana](https://citrusvariety.ucr.edu/crc3868) informed the different shoulder height, peel pores and leaf button. |
| Satsuma | `ueno` 63 × 44 | `winter_satsuma` 65 × 48 | [Ueno](https://citrusvariety.ucr.edu/crc4223) and [Lange](https://citrusvariety.ucr.edu/ippn108) informed the flattened rind and broader lobes. |
| White grapefruit | `marsh` 95 × 82 | `pale_grapefruit` 88 × 84 | [Marsh](https://citrusvariety.ucr.edu/crc1565) and [Frost Marsh](https://citrusvariety.ucr.edu/crc3184) informed the pale, freckled skin. Check citrus diameters against the [UNECE size bands](https://unece.org/fileadmin/DAM/trade/agr/standard/standard/fresh/FFV-Std/English/14_CitrusFruit.pdf#page=8). |
| Cantaloupe | `netted_melon` 124 × 126 | `petit_gris` 114 × 111 | [Sugar Cube](https://www.johnnyseeds.com/vegetables/melons/cantaloupe-muskmelon/sugar-cube-f1-melon-seed-4399.54.html) informed the dense, raised cork pattern. [Petit Gris fruit](https://www.threshseed.com/products/petite-gris-de-rennes) has a golden cast and light ribs. [Harvest mass](https://www.marysheirloomseeds.com/products/petit-gris-de-rennes-melon) guided the smaller fruit. |
| Pomegranate | `ruby_pomegranate` 87 × 92 | `dark_pomegranate` 77 × 83 | [Fruit size by harvest](https://hrcak.srce.hr/en/file/476705#page=4) provided a scale reference. The hollow flowers have different tooth counts. The smaller fruit is below the cited annual means. |

<details>
<summary>Valencia and Salustiana oranges</summary>

![Oval and round sweet oranges with small clipped green buttons](reviews/juicing_orange.webp)

[Inspect in Models](http://localhost:3019/?id=juicing_orange). The Valencia has a taller body. The Salustiana is a little wider than tall and has a finer peel. Both have a five-lobed green button at the top and a dry blossom scar on the underside. The 62 and 67 mm fruit both fit the 85 mm guide.

</details>

<details>
<summary>Early and winter satsumas</summary>

![Flat early Ueno with a light shoulder beside a fuller winter mandarin](reviews/satsuma.webp)

[Inspect in Models](http://localhost:3019/?id=satsuma). The early Ueno has a larger dimple under the stem and a lighter shoulder. The winter specimen has more volume above the grip and a deeper orange rind. Neither model opens or peels.

</details>

<details>
<summary>Marsh and pale grapefruit</summary>

![Yellow and cream grapefruit with two different shoulder profiles](reviews/white_grapefruit.webp)

[Inspect in Models](http://localhost:3019/?id=white_grapefruit). The 95 mm yellow Marsh has a lower shoulder. The paler 88 mm fruit is rounder, with a faint blush and small marks in the rind. Both need a wider opening than 85 mm. The 105 and 98 mm guided trials respectively allowed 5 mm of space on each side.

</details>

<details>
<summary>Netted and smooth-skinned cantaloupes</summary>

![Tan cork netting on the larger melon and pale ribs on the smaller one](reviews/cantaloupe.webp)

[Inspect in Models](http://localhost:3019/?id=cantaloupe). The larger fruit has a continuous network of pale cork over its tan rind. The normal map carries the fine height changes. The smaller yellow-ripe Petit Gris has broader ribs and green patches by the stem. Both are whole melons. The 124 and 114 mm widths need wide jaws for a side grasp.

</details>

<details>
<summary>Red and dark pomegranates</summary>

![Two angular pomegranates with different dry crowns and cheek colors](reviews/pomegranate.webp)

[Inspect in Models](http://localhost:3019/?id=pomegranate). The [Wonderful fruit](https://www.davewilson.com/nurseries/products/fruit-trees/pomegranate/wonderful_tree_form/) shows a bronze-red blush. [Black pomegranate photos](https://www.rosscreektropicals.com.au/products/pomegranate-black) show the purple rind and smaller, dark flower. The hollow crowns have uneven tips with a few dried fibers suggested by the texture inside. Rotate the fruit to see the stem scar on the opposite end. The red fruit needs wider jaws than the 85 mm guide.

</details>

### Stone fruit, figs, passion fruit, kiwis and persimmons

![Two rows of fruit on the same plane as the six original grocery items](market-fruit.webp)

| Ingredient | Middle row | Front row | Reference and visual cues |
| --- | --- | --- | --- |
| Apricot | `blush_apricot` 40 × 42 | `gold_apricot` 42 × 37 | [Apricot sizing](https://unece.org/fileadmin/DAM/trade/agr/standard/standard/fresh/FFV-Std/English/02_Apricots.pdf#page=5) and whole fruit photographs guided the seam between the cheeks and the shallow stem socket. |
| Peach | `yellow_peach` 72 × 73 | `white_peach` 66 × 60 | [Peach diameter checks](https://www.ams.usda.gov/sites/default/files/media/Peach_Inspection_Instructions%5B1%5D.pdf#page=16). The seam indents the shoulder. Diffuse flecks approximate fuzz. |
| Fig | `mission_fig` 41 × 54 | `green_fig` 47 × 49 | [Whole fig mass and proportions](https://krishikosh.egranth.ac.in/server/api/core/bitstreams/8b891a64-a536-4f3a-979a-5ce75b4925f8/content#page=56). A long dark neck contrasts with a broad, round green fruit. The cultivar names are descriptive. |
| Passion fruit | `purple_passion` 48 × 56 | `ripe_passion` 50 × 51 | [UC Davis dimensions](https://postharvest.ucdavis.edu/ar/produce-facts-sheets/passion-fruit). One exterior has raised folds and creases, the other is smoother. Both are rigid. |
| Kiwi | `green_kiwi` 51 × 63 | `gold_kiwi` 48 × 64 | [Hayward measurements](https://pubmed.ncbi.nlm.nih.gov/17710584/) and [green and gold kiwi skins](https://www.zespri.com/en-US/blogdetail/green-vs-gold-kiwifruit). Hair and lenticels use surface maps. |
| Persimmon | `fuyu` 81 × 63 | `flat_persimmon` 76 × 53 | [Flat and round fruit types](https://ask.ifas.ufl.edu/publication/hs1493). Four curled sepals and a dry cut stalk meet the shoulder. |

<details>
<summary>Blushed and round gold apricots</summary>

![Tall apricot with a coral cheek beside a rounder golden one](reviews/apricot.webp)

[Inspect in Models](http://localhost:3019/?id=apricot). [Blenheim](https://www.davewilson.com/nurseries/products/fruit-trees/apricot/blenheim_royal/) and [Goldcot](https://www.davewilson.com/nurseries/products/fruit-trees/apricot/goldcot/) photographs inform the color and profile. Unequal cheeks meet at a shallow crease that turns up to a recessed stalk scar. The fine nap comes from the material maps. Neither fruit contains a separate pit.

</details>

<details>
<summary>Yellow and white peaches</summary>

![Two peaches with different heights and different suture directions](reviews/peach.webp)

[Inspect in Models](http://localhost:3019/?id=peach). [Redhaven](https://www.davewilson.com/nurseries/products/fruit-trees/peach-yellow/redhaven/) and [White Lady](https://www.davewilson.com/nurseries/products/fruit-trees/peach-white/white_lady/) show how the surface color varies. One peach has a deep red patch over yellow, the other a softer pink flush over cream. The single seam turns in opposite directions on the two fruits. Both keep a small flat patch at the blossom end to rest on the counter.

</details>

<details>
<summary>Dark and green figs</summary>

![Dark blue-purple fig with a tall neck and wider green fig with a short one](reviews/fig.webp)

[Inspect in Models](http://localhost:3019/?id=fig). The [Black Mission comparison](https://californiafigs.com/choose-california/fig-varieties/) shows bloom over a dark skin. The [Adriatic photographs](https://www.figdatabase.com/variety-details/1942/adriatic) show a yellow-green exterior. Follow each curve through the clipped stem, then rotate the model to see the small red eye underneath. These are rigid whole figs.

</details>

<details>
<summary>Smooth and wrinkled passion fruit</summary>

![Taller smooth and round wrinkled purple passion fruit at common scale](reviews/passion_fruit.webp)

[Inspect in Models](http://localhost:3019/?id=passion_fruit). The [whole fruit comparison](https://baytropics.nz/blog/f/passionfruit-is-sweeter-when-wrinkled) and [wrinkled examples](https://www.melissas.com/collections/essentials-for-mothers-day/products/passion-fruit) show the difference in the rind. Both the smaller camera mesh and the full mesh carry the folds, with matching shadows and texture across the surface. The grip still acts on the convex body. Select the specimen to choose a fixed appearance.

</details>

<details>
<summary>Fuzzy and gold kiwifruit</summary>

![Broader brown kiwi with a textured nap beside a smoother bronze kiwi](reviews/kiwi.webp)

[Inspect in Models](http://localhost:3019/?id=kiwi). The [whole green fruit](https://www.melissas.com/collections/fruit-all/products/kiwi) and [green and gold comparison](https://www.zespri.com/en-US/blogdetail/green-vs-gold-kiwifruit) show the short hairs and smooth bronze peel. The models share the dry ring at the stem end. The fine hairs appear in the color, roughness and normal maps only.

</details>

<details>
<summary>Fuyu and flat persimmons</summary>

![Fuyu and flat persimmons with separate curled sepals and a short cut stalk.](reviews/persimmon.webp)

[Inspect in Models](http://localhost:3019/?id=persimmon). The [Fuyu photographs](https://www.melissas.com/collections/seasons-best/products/fuyu-persimmons) show how the calyx drapes over the top. Each fruit has four veined sepals with uneven edges and a stubby stalk. The rounder fruit has a dry brown cap and a deeper orange blush. The flat one has a greener cap and stronger seams. These are family references. Dimensions, ripeness and the stalk cut are estimates, and the cap stays rigid.

</details>

### Roots, swollen stems and mushrooms

![Globe and white-tip radishes, red and gold beets, green and purple kohlrabi and two chestnut mushroom caps](market-roots.webp)

| Ingredient | Middle row | Front row | Reference and visual cues |
| --- | --- | --- | --- |
| Radish | `globe_radish` 31 × 39 | `white_tip` 24 × 41 | [Market radishes](https://www.johnnyseeds.com/growers-library/vegetables/radishes/radishes-key-growing-information.html). The roots are trimmed and the white tip has a longer taper. |
| Beetroot | `red_beet` 66 × 77 | `gold_beet` 61 × 69 | [Harvest diameters](https://extension.umn.edu/garden-and-home/yard-and-garden/gardening-in-minnesota/harvesting-and-storing-home-garden-vegetables) and [golden beet photographs](https://www.johnnyseeds.com/vegetables/beets/specialty-beets/touchstone-gold-beet-seed-2818.html). The roots retain skin scars and cut petioles. |
| Kohlrabi | `green_kohlrabi` 86 × 78 | `violet_kohlrabi` 80 × 79 | [Harvest size](https://cales.arizona.edu/crops/public/docs/Azkohlrabi.pdf#page=3). The swollen stem has cut stalks on the shoulders as well as the top. |
| Chestnut mushroom | `brown_button` 36 × 33 | `brown_cap` 47 × 37 | [UC Davis cap sizes](https://postharvest.ucdavis.edu/produce-facts-sheets/mushroom). Compare the closed rim with the exposed underside. Gills use a map. The contact hull fills the undercut. |

<details>
<summary>Radishes with clipped leaves and root tips</summary>

![Red globe and white-tip radishes under one camera](reviews/radish.webp)

[Inspect in Models](http://localhost:3019/?id=radish). The [round type](https://www.johnnyseeds.com/vegetables/radishes/round-radishes/rover-f1-radish-seed-664.59.html) has six pale-centered stalks, while the oval root has five. Its irregular white band uses a [French Breakfast radish](https://www.johnnyseeds.com/vegetables/radishes/long-french-radishes/french-breakfast-organic-radish-seed-4088G.html) as a color reference. Both are posed upright on a small trimmed tip. The lower cheek of the round model is fuller than the smooth contact proxy. Its visible volume is about 5% larger.

</details>

<details>
<summary>Red and golden beets</summary>

![Two trimmed beetroots in the same frame](reviews/beetroot.webp)

[Inspect in Models](http://localhost:3019/?id=beetroot). The [red beet](https://www.johnnyseeds.com/vegetables/beets/round-red-beets/red-ace-organic-pelleted-f1-beet-seed-2841GP.11.html) tapers into a short root below a cluster of burgundy stalks. The [golden type](https://www.johnnyseeds.com/vegetables/beets/specialty-beets/touchstone-gold-organic-beet-seed-2818G.html) has a broader base and yellow-green stalks. The rootlet grooves and interrupted cork marks are visible near the underside. The leaves have been trimmed away and both models stand on the cut root end.

</details>

<details>
<summary>Green and violet kohlrabi</summary>

![Two trimmed kohlrabi with staggered petioles, leaf scars and exposed pith](reviews/kohlrabi.webp)

[Inspect in Models](http://localhost:3019/?id=kohlrabi). The [Terek](https://www.johnnyseeds.com/vegetables/kohlrabi/fresh-market-kohlrabi/terek-f1-kohlrabi-seed-3302.html) and [Kolibri](https://www.johnnyseeds.com/vegetables/kohlrabi/fresh-market-kohlrabi/kolibri-organic-f1-kohlrabi-seed-320G.56.html) photos show where leaf stalks attach. Both representative stems have clipped tops, offset side stalks and older scars lower down. The green one needs at least 86 mm across the middle. The violet one fits the 85 mm check gripper.

</details>

<details>
<summary>Chestnut mushrooms from above and below</summary>

![Small closed button and larger open cap at their modeled sizes](reviews/chestnut_mushroom.webp)

[Inspect in Models](http://localhost:3019/?id=chestnut_mushroom). The [Mushroom Council](https://www.mushroomcouncil.com/mushroom-101/varieties/crimini/) shows the brown button. [Australian Mushrooms](https://www.australianmushrooms.com.au/tips-tricks-facts/) shows an intact pale veil on Swiss browns and exposed gills on a larger portabella. The latter guided the open underside only.

<img src="reviews/brown_button-under.webp" alt="Closed membrane with a short cut stem" width="40%"> <img src="reviews/brown_cap-under.webp" alt="Dark gills under the pale edge of the open mushroom" width="49%">

The recessed cap and ring on the open stem are modeled in the mesh. Color and normal maps give the individual gills their ridges. The collision hull spans the recess, so grip the sides. Neither mushroom supports hooking a finger under the cap.

</details>

### Eggplants and winter squash

![The original eggplant beside two replacements, followed by the original squash and two replacements](market-squash.webp)

Here the original starts each group of three. The two eggplants are `aubergine` (80 × 162) and `violet_eggplant` (55 × 176). Compare the shoulder taper and the length of the calyx with these [variety photographs](https://www.johnnyseeds.com/on/demandware.static/-/Library-Sites-JSSSharedLibrary/default/dwd42f7747/assets/information/eggplant-varieties-comparison-chart.pdf#page=1). The two squash are `butternut` (107 × 210) and `honeynut` (87 × 161). The second has a narrower neck, orange skin and residual green streaks. [Honeynut weight and photographs](https://www.johnnyseeds.com/vegetables/squash/winter-squash/honeynut-organic-butternut-squash-seed-3365G.51.html) informed its size and color.

<details>
<summary>Black and long violet eggplants</summary>

![The broader black eggplant and curved long violet eggplant at a common scale](reviews/eggplant.webp)

[Inspect in Models](http://localhost:3019/?id=eggplant). The [Gaudi photographs](https://www.johnnyseeds.com/vegetables/eggplant/italian-eggplants/gaudi-organic-f1-eggplant-seed-4657G.54.html) show a glossy belly and tight green cap. [Orient Express](https://www.johnnyseeds.com/vegetables/eggplant/asian-eggplants/orient-express-f1-eggplant-seed-354.53.html) illustrates the bend in a long eggplant. The violet model combines a milder curve with a green stalk. The separate blades follow each shoulder. Both caps are rigid and outside the gripping surface.

</details>

<details>
<summary>Butternut and Honeynut squash</summary>

![Long tan butternut and shorter green-streaked Honeynut with fluted stems](reviews/butternut_squash.webp)

[Inspect in Models](http://localhost:3019/?id=butternut_squash). The [Waltham fruit](https://www.johnnyseeds.com/vegetables/squash/winter-squash/waltham-butternut-butternut-squash-seed-671.36.html) guided the longer neck and warm tan skin. The Honeynut retains green patches as it ripens. Both have shallow grooves, an angled cut stem and a dry blossom scar.

Use the widest part of the lower body for a side grasp. The convex collision shape bridges the waist. The 85 mm check gripper cannot span either model. Allowing 5 mm of space per side gives openings of 117 and 97 mm respectively. Both passed the guided lift at these openings.

</details>

## What was verified

* The [individual records](reviews/market-produce.csv) include reference IDs, mass, hand contact span and height, filled collision volume, triangle count and SHA-256 digests. The [photo index](reviews/market-photos.csv) identifies reference pages and the exact images inspected. Photographs served as family or cultivar references only. All models and textures are procedural.
* Each replacement fits its own source model at native scale. The 34 exported GLBs were checked for closed shells, attachment, local dimensions, support height and matching native camera views. The paired GGG files round-trip. The [release checks](fresh.md#recheck-a-release) cover the two published angles, optional rear and underside views and stable placement in RoboPhysics.
* All dimensions, masses and contact parameters are estimates. The grip width spans opposite sides at the broadest cross-section. Stem details are visual. Collision uses a rigid convex envelope. The tests do not establish how real produce rolls, deforms, cuts or bruises, or whether a given robot can lift it.
