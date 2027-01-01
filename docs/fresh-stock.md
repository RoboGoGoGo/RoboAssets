# Market produce in Models

[Browse whole produce](fresh.md) · [Model and release records](reviews/fresh-stock.csv) · [Reference photographs and checksums](reviews/fresh-stock-photos.csv)

Each ingredient has a stable name, a catalog model and a choice of whole specimens. The first model in the [object index](../src/roboassets/data/object_types.json) supplies the default catalog ID. Choosing a specimen replaces its geometry, contacts, mass and appearance. Existing recipes with explicit selections keep their keys. Use `ra.load` or **Original model** in Studio to inspect the unmodified catalog version.

```python
import roboassets as ra

food = "bell_pepper"
key = ra.pick_variant(food, seed=8, slot="sink", grasp_mm=(40, 80))
asset = ra.load_variant(food, key)
assert asset.name == "pbr_bell_pepper"
assert asset.specimen == key
info = ra.model_info(food, variant=key)
print(info["size_mm"], info["mass_g"], info["grip_points_mm"])

room = ra.kitchen_recipe(404750, stock="produce", density="cluttered")
edited = ra.swap_specimen(room, key, slot="wash_sink_1")
placed = next(p for p in ra.kitchen(**edited).places if p.name == "wash_sink_1")
assert placed.asset == asset
```

**View in kitchen** opens a furnished example with an exact key. Examples rotate through the 30 layouts and use different room sizes when a layout repeats. The placement label can retain an older name such as `pbr_carrot`. Check the installed model and its specimen to see which ingredient is on that shelf.

Measurements below describe the authored models in millimetres in their resting pose. Dimensions, mass, friction and surface appearance are estimates. The photographs show the fruit types and remain with their publishers. The rigid models support placement and parallel gripping. They have no deformable flesh, internal seeds, cutting or spoilage.

## Bell peppers

[Inspect four bell peppers](http://localhost:3019/?id=pbr_bell_pepper) · [Compare sizes](http://localhost:3019/kitchens/produce/?specimen=red_bell) · [Swap the pepper in the sink](http://localhost:3019/kitchens/?seed=404750&stock=produce&density=cluttered&pick.wash_sink_1=red_bell&focus=wash_sink_1)

![Four whole peppers in the same metric camera frame](reviews/bell_pepper.webp)

| Key | Body width × depth × total height | Mass | Reference and construction |
| --- | --- | --- | --- |
| `red_bell` | 80 × 80 × 101 | 195 g | [Red](https://thegreengrocer.co.uk/product/red-pepper/) with thick shoulders, four deep channels and an arched stalk |
| `green_bell` | 82 × 82 × 89 | 171 g | [Green](https://thegreengrocer.co.uk/product/green-pepper/) with a broad base, low crown and recurved cut stem |
| `yellow_bell` | 73 × 73 × 110 | 191 g | [Yellow](https://thegreengrocer.co.uk/product/yellow-pepper/) with long, gently tapering sides and shallow flutes |
| `orange_bell` | 76 × 76 × 92 | 163 g | [Orange](https://thegreengrocer.co.uk/product/orange-pepper/) with two fused quarters forming one wide cheek |

The [mixed pack](https://thegreengrocer.co.uk/product/mixed-pepper-pack/) shows variation across lobes and shoulders. [Table 1 of the physical property study](https://fagr.stafpu.bu.edu.eg/Agricultural%20Engineering/1232/publications/Mohamed%20Tohamey%20Afify_Research%20No.7.pdf#page=5) informed the estimated masses. Dividing the model mass by the volume enclosed by the outer skin gives 0.66–0.73 g/cm³ for these hollow fruits. The convex collision shape bridges the valleys and omits the stem. The gripper contacts lie on the widest cheeks. All four completed a guided 80 mm lift and release with 85 mm jaws at 10 N per jaw.

## Mangoes

[Inspect the mangoes](http://localhost:3019/?id=pbr_mango) · [Compare sizes](http://localhost:3019/kitchens/produce/?specimen=ataulfo) · [Change the mango on the refrigerator shelf](http://localhost:3019/kitchens/?seed=409428&stock=produce&density=cluttered&swap.pbr_bell_pepper=pbr_mango&pick.pbr_bell_pepper=ataulfo&focus=pbr_bell_pepper)

![Three mangoes in one metric frame](reviews/mango.webp)

| Key | Resting dimensions | Grip | Mass | Reference and construction |
| --- | --- | --- | --- | --- |
| `ataulfo` | 70 × 57 × 108 | 57 | 215 g | [Honey](https://www.mango.org/industry/varieties-availability/) with a small beak, a curved cheek and fine amber freckles |
| `tommy_atkins` | 86 × 71 × 115 | 71 | 368 g | [Tommy Atkins](https://www.mango.org/industry/varieties-availability/) with full shoulders and a patchy red blush over yellow and green |
| `keitt` | 89 × 76 × 126 | 76 | 462 g | [Keitt](https://www.mango.org/blog/keitt-mangos/) with a green oval body, a yellow shoulder and pale lenticels |

The mangoes rest on their broad stem end. Each has a narrow grip across the cheeks and a thicker profile along the stone. For example, Keitt fits 85 mm jaws even though it measures 89 mm along the other horizontal axis. Each passed a guided 80 mm lift and release at 10 N per jaw. The [shop photo](https://thegreengrocer.co.uk/product/mango/) supplies additional family evidence.

At L1, elliptical rings define the body in three dimensions. The Honey mango has three convex pieces along its bend. The two larger mangoes each use one. Studio and native physics share the rings. MuJoCo uses the convex pieces and a coarser untextured skin. URDF, SDF and USD approximate the rings with adjacent boxes. L0 has a single bounding box.

## Potatoes

[Inspect in Models](http://localhost:3019/?id=pbr_potato) · [Compare sizes](http://localhost:3019/kitchens/produce/?specimen=russet_burbank) · [Try in the kitchen](http://localhost:3019/kitchens/?seed=414091&stock=produce&density=cluttered&pick.pbr_carrot=russet_burbank&focus=pbr_carrot)

![Russet Burbank, Yukon Gold and Red Norland in one metric frame](reviews/potato.webp)

| Key | Resting dimensions | Grip | Mass | Reference and construction |
| --- | --- | --- | --- | --- |
| `russet_burbank` | 111 × 65 × 59 | 65 | 278 g | [Russet Burbank](https://idahopotato.com/directory/varieties/2) with two blunt ends, a nearly straight flank and a light, corky network on the skin |
| `yukon_gold` | 84 × 71 × 61 | 71 | 228 g | [Yukon Gold](https://idahopotato.com/directory/varieties/30) with a high, rounded cheek and small pinkish eyes |
| `red_norland` | 74 × 60 × 54 | 60 | 151 g | [Norland](https://idahopotato.com/directory/varieties/16) with a short, broad heel and a slight red sheen |

The eyes are small depressions with crescent scars. The end that attached to the plant has a dry, recessed navel. The shop photograph of [washed potatoes](https://thegreengrocer.co.uk/product/washed-white-potatoes/) provides a family comparison. The estimates use the volume enclosed by each skin and a density near 1.08 g/cm³, informed by the [Alaska variety trial](https://www.uaf.edu/afes/publications/database/variety-trials/files/pdfs/C110.pdf#page=4). Each lies on its side. The gripper closes across the short axis, so even the 111 mm baking potato fits 85 mm jaws.

## Sweet potatoes

[Inspect in Models](http://localhost:3019/?id=pbr_sweet_potato) · [Compare sizes](http://localhost:3019/kitchens/produce/?specimen=covington) · [Try in the kitchen](http://localhost:3019/kitchens/?seed=418770&stock=produce&density=cluttered&pick.pbr_cucumber=covington&focus=pbr_cucumber)

![Covington, Carolina Ruby and Purple Splendor at the same scale](reviews/sweet_potato.webp)

| Key | Resting dimensions | Grip | Mass | Reference and construction |
| --- | --- | --- | --- | --- |
| `covington` | 148 × 73 × 69 | 73 | 369 g | [Covington](https://potatoes.cals.ncsu.edu/sweetpotato/sweetpotato-varieties/) with a broad rose shoulder and a fine upturned tip |
| `carolina_ruby` | 161 × 67 × 61 | 67 | 317 g | [Carolina Ruby](https://potatoes.cals.ncsu.edu/sweetpotato/sweetpotato-varieties/) with a deep red flank, an arched upper edge and a narrower waist |
| `purple_splendor` | 122 × 75 × 67 | 75 | 332 g | [Purple Splendor](https://potatoes.cals.ncsu.edu/sweetpotato/sweetpotato-varieties/) with blunt shoulders, pale surface scuffs and a dark purple skin |

NC State’s variety photographs show whole and cut roots. These are whole roots only. Shallow lengthwise grooves guide the lateral scars and abraded patches on the skin. All three rest with the center of mass above the support area. The estimated masses use the full skin volume and a density of about 1.0–1.05 g/cm³. The `sweet_potato` type is separate from `potato`.

## Carrots

[Inspect in Models](http://localhost:3019/?id=pbr_carrot) · [Compare sizes](http://localhost:3019/kitchens/produce/?specimen=bolero) · [Try in the kitchen](http://localhost:3019/kitchens/?seed=423449&stock=produce&density=cluttered&pick.pbr_cucumber=bolero&focus=pbr_cucumber)

![Three trimmed carrots with different root profiles at one scale](reviews/carrot.webp)

| Key | Resting dimensions | Grip | Mass | Reference and construction |
| --- | --- | --- | --- | --- |
| `bolero` | 187 × 32 × 29 | 32 | 102 g | [Bolero](https://www.johnnyseeds.com/vegetables/carrots/storage-carrots/bolero-f1-carrot-seed-216.html) with a near-cylindrical Nantes profile, low ridges and a rounded tip |
| `royal_chantenay` | 132 × 41 × 37 | 41 | 83 g | [Royal Chantenay](https://www.westcoastseeds.com/products/royal-chantenay) with broad shoulders and a sharp taper |
| `cosmic_purple` | 182 × 31 × 29 | 31 | 64 g | [Cosmic Purple](https://www.westcoastseeds.com/products/cosmic-purple) with a dark shoulder and a long, slender Danvers tip |

The sellers’ descriptions give length ranges or typical lengths. Width, height and mass are estimates. The [packed carrot photograph](https://thegreengrocer.co.uk/product/carrot-pack/) shows the trimmed state. The models include the cut leaf bases, pale transverse ridges and curved root tips. The grip point follows the shoulder along each root. All three stayed in position on a level board and passed a guided lift. A guided test does not simulate twisting in the fingers.

## Cucumbers

[Inspect in Models](http://localhost:3019/?id=pbr_cucumber) · [Compare sizes](http://localhost:3019/kitchens/produce/?specimen=telegraph) · [Try in the kitchen](http://localhost:3019/kitchens/?seed=428128&stock=produce&density=cluttered&pick.pbr_cucumber=telegraph&focus=pbr_cucumber)

![Long greenhouse, field and mini cucumbers on one scale](reviews/cucumber.webp)

| Key | Resting dimensions | Grip | Mass | Reference and construction |
| --- | --- | --- | --- | --- |
| `telegraph` | 273 × 43 × 42 | 43 | 321 g | [Telegraph Improved](https://territorialseed.com/products/cucumber-telegraph-improved) with long, shallow ridges and dark green skin |
| `marketmore_76` | 209 × 49 × 45 | 49 | 279 g | [Marketmore 76](https://www.westcoastseeds.com/products/slicing-marketmore) with a thicker middle, pale stripes and small raised bumps |
| `picolino` | 117 × 34 × 33 | 34 | 79 g | [Picolino](https://www.johnnyseeds.com/featured/greenhouse-performers/greenhouse-cucumbers/picolino-organic-f1-cucumber-seed-3542G.html?cgid=greenhouse-cucumbers) with a compact body, a clipped stem and a light blossom end |

The [shop photograph](https://thegreengrocer.co.uk/product/cucumber/) shows longer fruit for comparison. All three fall within the growers’ stated length ranges. Other measurements are estimates. Even though the longest is more than twice the length of the shortest, they all fit the same full-size shelf placement. Surface bumps and peel ribs are visual details.

## Bananas

[Inspect in Models](http://localhost:3019/?id=pbr_banana) · [Compare sizes](http://localhost:3019/kitchens/produce/?specimen=yellow_banana) · [Try in the kitchen](http://localhost:3019/kitchens/?seed=432807&stock=produce&density=cluttered&pick.pbr_cucumber=yellow_banana&focus=pbr_cucumber)

![Three curved whole bananas on the same plane](reviews/banana.webp)

| Key | Resting dimensions | Grip | Mass | Reference and construction |
| --- | --- | --- | --- | --- |
| `yellow_banana` | 198 × 38 × 78 | 38 | 153 g | [Yellow banana](https://thegreengrocer.co.uk/product/bananas/) with a raised stalk, five twisted facets and dry blossom cap |
| `baby_banana` | 112 × 31 × 46 | 31 | 55 g | [Baby banana](https://www.melissas.com/products/baby-bananas) with a short lower arc, golden skin and more pronounced freckles |
| `red_banana` | 158 × 46 × 67 | 46 | 174 g | [Red banana](https://www.melissas.com/products/red-bananas) with a thick neck, copper-red skin and olive blossom end |

The [mixed bunches](https://www.melissas.com/products/banana-sampler) informed the relative size, skin tone and curvature of each type. Each model is one unpeeled fruit. The segmented L1 body leaves space under the tips and above the inner curve. An 8 mm bead fits below both ends on the board and halfway along a straight line between the tops of the two ends. The L0 box fills that space.

## Ginger

[Inspect in Models](http://localhost:3019/?id=pbr_ginger) · [Compare sizes](http://localhost:3019/kitchens/produce/?specimen=ginger_hand) · [Try in the kitchen](http://localhost:3019/kitchens/?seed=437486&stock=produce&density=cluttered&swap.pbr_carrot=pbr_ginger&pick.pbr_carrot=ginger_hand&focus=pbr_carrot)

![Mature branched ginger, a young hand with three pink shoots and a single trimmed knuckle](reviews/ginger.webp)

| Key | Resting dimensions | Grip | Mass | Reference and construction |
| --- | --- | --- | --- | --- |
| `ginger_hand` | 126 × 84 × 36 | 32 | 120 g | [Mature ginger](https://thegreengrocer.co.uk/product/ginger/) with a cut yellow face, paired stubs and uneven scar bands. |
| `young_ginger` | 102 × 75 × 31 | 27 | 72 g | [Young ginger](https://importfood.com/products/fresh-thai-produce/item/fresh-hawaiian-ginger-10-oz-via-priority-mail) with ivory skin, angled new growth and pink tips. |
| `ginger_knuckle` | 79 × 37 × 33 | 37 | 55 g | [A single knuckle](https://thegreengrocer.co.uk/product/ginger/) with a gentle bend, rounded tip and narrower cut end. |

The main root rests on a shallow flat. The two hands have separate collision shapes for the shoots. A 12 mm pad can pass between them at the marked grip. Use the full width including shoots for a shelf and the narrower central span for the jaws. The visible surfaces overlap at the joins, so the review records the volume of their union. The shoots stay attached during handling.

## Sweet corn

[Inspect in Models](http://localhost:3019/?id=pbr_sweet_corn) · [Compare sizes](http://localhost:3019/kitchens/produce/?specimen=gold_standard) · [Try in the kitchen](http://localhost:3019/kitchens/?seed=442165&stock=produce&density=cluttered&pick.avocado=gold_standard&focus=avocado)

![Yellow, bicolor and white ears shucked and shown to scale](reviews/sweet_corn.webp)

| Key | Resting dimensions | Grip | Mass | Reference and construction |
| --- | --- | --- | --- | --- |
| `gold_standard` | 46 × 46 × 199 | 46 | 239 g | [Gold Standard](https://www.crookham.com/products/US/sweet-corn-fresh-market) has 18 yellow rows and tapers early toward a small tip. |
| `temptress` | 48 × 48 × 194 | 48 | 277 g | [Temptress](https://www.crookham.com/products/US/sweet-corn-fresh-market) has a blunt end and 16 rows with white kernels distributed among the yellow. |
| `diamond_mine` | 47 × 47 × 197 | 47 | 252 g | [Diamond Mine](https://www.crookham.com/products/US/sweet-corn-fresh-market) has 16 close-set white rows and a longer stalk remnant. |

The [grower’s variety table](https://www.crookham.com/products/us/data-sweet-corn-fresh-market) gives typical diameters, lengths and row counts. We modeled shucked ears near the listed 20 cm length with a trimmed stalk for an upright resting pose. The grooves deform the mesh in both camera resolutions. The gripper sees the outer envelope, and individual kernels remain attached.

## Coconuts

[Inspect in Models](http://localhost:3019/?id=pbr_coconut) · [Compare sizes](http://localhost:3019/kitchens/produce/?specimen=brown_coconut) · [Try in the kitchen](http://localhost:3019/kitchens/?seed=446707&stock=produce&density=cluttered&pick.pbr_broccoli=brown_coconut&focus=pbr_broccoli)

![Mature brown shell with loose fibres, diamond-cut young coconut and round shaved coconut](reviews/coconut.webp)

| Key | Resting dimensions | Grip | Mass | Reference and construction |
| --- | --- | --- | --- | --- |
| `brown_coconut` | 111 × 111 × 124 | 111 | 602 g | [A mature dehusked shell](https://www.johnvenaproduce.com/product/coconut) with three recessed eyes, uneven ridges and 277 tapered coir strands. |
| `diamond_coconut` | 119 × 119 × 141 | 119 | 1000 g | [A young coconut](https://cocohitech.com/top-kinds-of-of-young-coconut/) with individually cut sides, steep cap and bevelled base. |
| `shaved_coconut` | 102 × 102 × 109 | 102 | 492 g | [A round shaved coconut](https://www.johnvenaproduce.com/product/coconut) with three pale seams and patches of remaining husk. |

All three exceed an 85 mm opening. Use **Grip test** and choose the offered wider opening. The shell carries the load, and the fibres are visual detail. The [brown coconut grades](https://caishenresources.com/products/mature-coconuts/) and [young coconut photos](https://cocohitech.com/top-kinds-of-of-young-coconut/) guided the estimates. The [three eyes](https://thethingswellmake.com/choose-coconut-open/) are surface depressions. These coconuts stay closed and contain no simulated water.

## Broccoli

[Inspect in Models](http://localhost:3019/?id=pbr_broccoli) · [Compare sizes](http://localhost:3019/kitchens/produce/?specimen=calabrese) · [Try in the kitchen](http://localhost:3019/kitchens/?seed=451373&stock=produce&density=cluttered&pick.pbr_broccoli=calabrese&focus=pbr_broccoli)

![Open green Calabrese, compact blue-green Green Magic and a taller Purple Magic head](reviews/broccoli.webp)

| Key | Resting dimensions | Grip | Mass | Reference and construction |
| --- | --- | --- | --- | --- |
| `calabrese` | 138 × 130 × 145 | 39 | 303 g | [Calabrese](https://thegreengrocer.co.uk/product/calabrese-broccoli/) has a tall cut stalk and irregular spreading clusters. |
| `green_magic` | 126 × 120 × 128 | 36 | 264 g | [Green Magic](https://sakatahomegrown.com/homegrown/green-magic/) has dense blue-green buds, a low dome and three small leaves. |
| `purple_magic` | 144 × 140 × 146 | 42 | 403 g | [Purple Magic](https://www.johnnyseeds.com/vegetables/broccoli/standard-broccoli/purple-magic-f1-broccoli-seed-4956.html) has dark buds, magenta stems and longer bracts. |

The [Purple Magic variety description](https://all-americaselections.org/product/broccoli-purple-magic/) helped set the upper mass estimate. Place jaws on the stalk below the forks from the side. The 12 mm contact band stays clear in both camera meshes. A top approach with narrow jaws would hit the crown. The collision model spans the small gaps between stems, and the volume in the skin column is the union of all visible pieces. Leaves and florets stay rigid.

## Cauliflower

[Inspect in Models](http://localhost:3019/?id=pbr_cauliflower) · [Compare sizes](http://localhost:3019/kitchens/produce/?specimen=white_cauliflower) · [Try in the kitchen](http://localhost:3019/kitchens/?seed=34201&stock=produce&density=cluttered&swap.pbr_broccoli=pbr_cauliflower&pick.pbr_broccoli=white_cauliflower&focus=pbr_broccoli)

![White, orange and purple cauliflower, with different curds and leaf wrapping](reviews/cauliflower.webp)

| Key | Resting dimensions | Grip | Mass | Reference and construction |
| --- | --- | --- | --- | --- |
| `white_cauliflower` | 158 × 158 × 133 | 158 | 794 g | [White cauliflower](https://thegreengrocer.co.uk/product/cauliflower/) with a short, tightly wrapped ivory head and eight green leaves. |
| `cheddar_cauliflower` | 152 × 152 × 129 | 152 | 691 g | [Cheddar](https://www.holmesseed.com/cheddar-f1/) has a looser orange curd and six trimmed leaves. |
| `graffiti_cauliflower` | 161 × 161 × 138 | 161 | 815 g | [Graffiti](https://www.damseeds.com/products/graffiti-hybrid) has a purple dome with eight dark, pink-ribbed leaves. |

The [UC Davis guide](https://postharvest.ucdavis.edu/ar/produce-facts-sheets/cauliflower) provides a scale reference for market heads. The cut base supports the head, the two bare sides determine grip span, and the outer leaves set the depth. As with broccoli, the review uses the union of visible solids. A wide gripper can carry the head as a unit. The leaves stay fixed to the base.
