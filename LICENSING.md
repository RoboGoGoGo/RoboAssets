# Licensing

Original software in this repository, including Python, Rust, shaders,
JavaScript, configuration, code examples and procedural asset generators,
is licensed under the Apache License 2.0. See [LICENSE](LICENSE).

Original documentation, prose, diagrams, illustrations, screenshots, videos,
textures and non-code 3D asset files are licensed under Creative Commons
Attribution 4.0 International (CC BY 4.0). See
[LICENSE-CONTENT](LICENSE-CONTENT) and the
[license summary](https://creativecommons.org/licenses/by/4.0/). Code snippets
remain under the software license. Attribute the relevant RoboGoGoGo project
and contributors, retain the source link and license notice, and identify
modifications.

## RoboCasa365 models and previews

The [utensil pack](docs/imported-0.21.0.zip) and [previews](docs/reviews/robocasa.md#utensil-previews) adapt
Lightwheel AI models distributed by the [RoboCasa team](https://github.com/robocasa/robocasa#license)
under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Retain the
credits, source, license and modification notes in the review when sharing
them. The wider [inventory](docs/reviews/robocasa.csv) records the RoboCasa
collection license. Individual third-party terms still apply. The local
importer preserves a separate status for items with unresolved provenance.
Check the original item terms before sharing any local conversion. The
repository's content license only covers the project's own contributions.

## Construction parts

The [construction packs](docs/construction.md) adapt geometry from the
[LDraw official parts library](https://library.ldraw.org/) under
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
The [inventory](src/roboassets/data/construction.json) names the principal
author of each part. Each GLB lists file contributors, source and changes
in `asset.extras`. Retain those credits and identify further changes.

## Object library

The [inventory](docs/captures.csv) lists each source, author, license and conversion checksum.
The [notice](src/roboassets/data/captures.NOTICE.txt) describes coordinate changes,
embedded and compressed textures, new previews and rigid physics proxies.

- `scan_*` meshes and textures come from [Scanned Objects by Google Research](https://goo.gle/scanned-objects), © 2020 Google LLC, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Retain attribution and identify changes when sharing adaptations.
- `prop_*` assets from [Poly Haven](https://polyhaven.com/) are [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). See the inventory for individual artist credits.

## RG Mobile Duo

The [reference URDF](src/roboassets/data/mobile_dual_arm.urdf) comes from
RoboGoGoGo under the Apache License 2.0. The
[source notice](src/roboassets/data/mobile_dual_arm.NOTICE.txt) identifies the
original revision, credits and adaptations. Keep that notice and the license
with copies of the reference and its adaptations.

## Panda reference parameters

The [Panda parameter file](src/roboassets/data/panda.json) adapts the joint
and inertial data used by RoboPhysics. Its [source notice](src/roboassets/data/panda.NOTICE.txt)
identifies the revision, the transformations and the upstream robosuite
MIT license. The geometry and preview poses are original.

## Third-party material

This policy applies only to original work whose rights the project holds.
Third-party code, models, meshes, datasets, model weights, paper figures,
quoted material and other imported content retain their own licenses and
attribution requirements. Existing file notices, bundled license files,
`NOTICE` files, dependency notices and artifact-specific metadata take
precedence for that material. Repository licensing does not grant new rights
to third-party assets, datasets or model weights.

Previously granted licenses remain valid for copies distributed under them.
This policy does not revoke rights granted by earlier releases.
