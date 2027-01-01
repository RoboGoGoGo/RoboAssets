# Garlic presses

[Open OXO in Models](http://localhost:3019/?id=pbr_garlic_press) or [select it in a kitchen](http://localhost:3019/kitchens/?seed=706812&template=townhouse_bar&size=standard&stock=breakfast&density=everyday&household=87&placement=19&swap.drawers_3__drawer_1_bottom__82_m73=pbr_garlic_press&focus=drawers_3__drawer_1_bottom__82_m73&slot=drawers_3__drawer_1_bottom__82_m73&interaction=clean). Choose **Press test** then **Press & clean**. The camera moves into the chamber as the red teeth push 44 individual test pieces out of the square openings.

![Black grips, square die, red cleaner, ram, hinge and chamber after the stroke](reviews/oxo-press.webp)

[Open KONCIS in Models](http://localhost:3019/?id=ikea_30578194) or [see it in a townhouse drawer](http://localhost:3019/kitchens/?seed=706812&template=townhouse_bar&size=standard&stock=breakfast&density=everyday&household=87&placement=19&swap.drawers_3__drawer_1_bottom__82_m73=ikea_30578194&focus=drawers_3__drawer_1_bottom__82_m73&slot=drawers_3__drawer_1_bottom__82_m73&interaction=press). Choose **Press test** and **Press & remove** in Models. The timeline shows the angle, the estimated output and then the basket travel. Pause to inspect a pose. Orbit or zoom to take control of the camera. **Fit view** resumes automatic framing.

![The steel press closed, opened and disassembled, with close views of the die, moving pin and strainer](reviews/koncis-press.webp)

## Pick by function

The object type is `garlic_press`. Choose a design by what it does, the grip span, mass and space available. This example needs a removable strainer. The same item can be loaded as a portable tool or as a fixed-handle mechanism.

```python
import roboassets as ra

key = ra.pick_variant("garlic_press", seed=7, interaction="remove", grasp_mm=(0, 45))
info = ra.model_info("garlic_press", variant=key)
assert info["die"]["hole_count"] == 52
tool = ra.load_variant("garlic_press", key, fidelity="L1")
rig = ra.load_variant("garlic_press", key, fidelity="L2")
```

The kitchen uses the closed tool. KONCIS spans 44.027 mm across the steel tubes. OXO spans 45.084 mm across the black grips. All 335 eligible drawers keep their original household selection sequence. A manual swap or a new variant draw changes the item. The 32 mm minimum clearance is the separating distance to the other drawer contents and walls in the swept box check. The floor supports the tool throughout.

## OXO Good Grips 11107400

```python
key = ra.pick_variant("garlic_press", seed=7, interaction="clean")
assert key == "pbr_garlic_press"
rig = ra.load_variant("garlic_press", key, fidelity="L2")
world = ra.make_world([ra.Place("press", rig, (0, 0, 0.1))])
lever = world.key("press.lever", "effort")
world.step({lever: 0.28}, steps=58)
world.step({lever: -0.28}, steps=58)
world.reset()
```

[OXO](https://www.oxo.com/garlic-press-oxo.html) describes the die-cast zinc construction and reverse cleaner. [OXO UK](https://www.oxouk.com/products/kitchenware/tools-and-gadgets/garlic-press-with-built-in-cleaner/) lists 178 × 51 × 25 mm. The model measures 178.03 mm along Y, 59.53 mm across X and 28.62 mm high at rest. The head and pin caps follow the wider silhouette in the UK front view. A fitted projection overlaps 96.93% of its filled outline and 89.23% of the thresholded photograph. The bright zinc blends into the background. [Australia’s 48122](https://oxoaustralia.com.au/products/garlic-press) supplies supporting views of the ram and chamber only. The 389 g mass is an estimate based on a [related listing](https://www.nisbets.co.uk/oxo-good-grips-garlic-press/gg057). Internal dimensions, alloy density, friction and damping are estimates. Lettering and rubber compression are omitted.

The former block with a 5 × 5 grid is preserved for old files. The stock model has a D-shaped zinc cup, 44 square ports, a smooth ram and tapered cleaning teeth. The two grips support a free lift of 79.85 mm in an 80 mm friction-pad test. A 1,173-pose sweep found a minimum 0.11 mm gap at the hinge and 0.20 mm between teeth and die. The closed ram leaves 0.34 mm above the web. Both the 498 convex patches and the native box fixtures cleared the full reversal in 351 sampled poses each.

Use **Press GGG · Fixed handle** for one passive joint with 292.95° travel. Run `python examples/guide_cleaner.py` with MuJoCo installed to regenerate the 5.6 second trace. The fixture tilts 18°. Only the lever receives an applied torque. The solver integrates 44 independent rigid blocks at 10 kHz. All 44 touch the ram, die and comb and finish fully inside the cup. Peak measured overlap is 0.040 mm. Other tilts can allow a piece to fall out. The trace checks mechanical clearance. It omits crushing, adhesion and food rheology.

[Measurements and hashes](reviews/oxo-press.csv) · [Photo records](reviews/oxo-press-photos.csv) · [Stroke samples](reviews/oxo-press-stroke.csv)

## KONCIS 305.781.94

[IKEA US](https://www.ikea.com/us/en/p/koncis-garlic-press-stainless-steel-30578194/) lists 6¼ inches and [IKEA Canada](https://www.ikea.com/ca/en/p/koncis-garlic-press-stainless-steel-30578194/) lists 16 cm. This SKU previously used a 362 mm tall spice mill. The rebuilt model measures 51.09 × 159.57 × 31.92 mm on its side. Its estimated mass of 122 g uses the modeled steel volume and 7.9 g/cm³. The retail package weight includes packaging.

The current images show flush end caps, a transverse sleeve, two pivots, a smooth pressing disk and a basket that lifts out for rinsing. An [older underside photo](https://commons.wikimedia.org/wiki/File:Presse-ail_ik%C3%A9a_koncis_06.jpg) informed the four rings of 4, 10, 16 and 22 openings. That earlier family also had a version with pins on the disk. This model uses the smooth disk shown in the current photos. The hole pattern, 1.96 mm bores, clearances, masses, friction and stops are estimates. They are unsuitable as manufacturing dimensions.

Fitting one camera to the front photo at 800 × 800 gave 92.84% silhouette intersection over union. Filling each occupied scan line between the left and right edges gives 98.57% outer outline overlap. This second measure ignores the gap between the handles. Both scores reflect one view. [Photo sources and hashes](reviews/koncis-press-photos.csv) · [Geometry and file checks](reviews/koncis-press.csv)

### Motion and contact

The free model and MuJoCo mechanism use 823 convex pieces. The 17 visible shells are watertight. Rays through all 52 holes pass through both the visible floor and the contact mesh. Rays offset 1.25 mm hit metal. The two grip sites touch the released GLB. A free MuJoCo lift with frictional pads raised it 79.93 mm over 80 mm of pad travel.

The second pivot rides on the lever. The disk centers itself while in the sleeve, then swings clear. The guide holds the basket until 158° and prevents closing below that angle during withdrawal. Travel ends at 166° and 54 mm. A sweep at 0.25° intervals found a 0.28 mm minimum disk-to-floor gap. At 33 allowed open angles and 55 insertion depths, the smallest basket-to-disk distance was 0.80 mm.

```python
world = ra.make_world([ra.Place("press", rig, (0, 0, 0.1))])
lever = world.key("press.lever", "effort")
basket = world.key("press.basket", "effort")
world.step({lever: 0.23, basket: 0.0}, steps=78)
world.step({lever: 0.0, basket: 1.5}, steps=17)
world.step({lever: 0.0, basket: -1.5}, steps=17)
world.step({lever: -0.23, basket: 0.0}, steps=78)
world.reset()
```

Native fixtures use box approximations and a coupled guide coordinate for the disk. The nested MuJoCo and robot-description joints use the physical angle relative to the moving lever. Use `roboassets.collection.koncis_press.coordinates(angle, slide)` for these joint positions in radians and metres. Supply the guide controller when using external physics. The native **Press GGG · Fixed handle** download includes the mechanism. The regular GGG contains the portable tool.

### How much garlic comes out?

Run `python examples/guide_press.py` with MuJoCo installed to reproduce the 5.6 second trial. Computed torques drive the three joints under gravity at 2 kHz. The 281 displayed poses are 20 ms apart. The maximum tracking errors were below 0.00005 rad and 0.001 mm.

The [volume calculation](reviews/koncis-press-stroke.csv) starts with a 12.3 mm radius, 4.75 mm deep bed of pre-crushed garlic. Integrating the swept volume over that disk gives 2.125 mL displaced. Filling the beveled holes takes 0.143 mL, leaving 1.981 mL visible below the die. Studio distributes that volume across the 52 strands. Their surface texture and shape are illustrative. The trial omits food resistance, fracture, adhesion, dripping and particle interactions. It cannot predict the required hand force or the yield of a fresh clove.
