import { Download, ExternalLink } from "lucide-react";
import { format, label, type Pack } from "./catalog";
import { Copy, Link, repository, useStudio } from "./ui";

export function Downloads() {
  const { catalog } = useStudio();
  const count = (kind: "set" | "environment") =>
    catalog.items.filter((item) => item.kind === kind).length;
  const packs: Record<Pack["id"], [string, string, string]> = {
    browser: [
      "Offline 3D browser",
      "neighborhood_market",
      "Extract and open RoboAssets.html to inspect models and layouts without an internet connection. Requires WebGL 2 for 3D.",
    ],
    robots: [
      "Robots & joint models",
      "rg_mobile_duo",
      "GLB and native models for robots, hands, docks and accessories. Articulated models include URDF files, joint limits and pose presets. Includes the original RG Mobile Duo reference.",
    ],
    quality: [
      "Catalog audit",
      "family_sedan",
      "Model origins, creators, licenses, product sources, model estimates, actions, collision shapes, grasp annotations and possible duplicates for every preset. Includes CSV and JSON.",
    ],
    consoles100: [
      "Storage consoles",
      "record_cupboard_console",
      "100 models created by RoboAssets. Two adjoining storage bays with working drawers and doors.",
    ],
    towers100: [
      "Stepped storage towers",
      "record_cupboard_tower",
      "100 models created by RoboAssets. Tall cabinets with stepped side units and working hinges and slides.",
    ],
    pottery100: [
      "Studio pottery",
      "scalloped_moon_jar",
      "100 models created by RoboAssets. Hollow vessels with profiles from narrow-necked bottles to wide planters. Rigid models with static controls and estimated contacts.",
    ],
    lights100: [
      "Reading lamps",
      "capsule_bell_lamp",
      "100 models created by RoboAssets. Sculpted shades on stands, cantilevers and tripods. Rigid models with static controls and estimated contacts.",
    ],
    hifi100: [
      "Hi-fi speakers",
      "studio_three_way_speaker",
      "100 models created by RoboAssets. Loudspeaker cabinets with individual cones, dust caps and surrounds. Rigid models with static controls and estimated contacts.",
    ],
    mixers100: [
      "Mixers and audio processors",
      "rackmount_analog_console",
      "100 models created by RoboAssets. Control surfaces with channel strips, patch bays and meters. Rigid models with static controls and estimated contacts.",
    ],
    coffee100: [
      "Espresso machines",
      "surround_steam_brewer",
      "100 models created by RoboAssets. Countertop brewers with portafilters, boilers and drip trays. Rigid models with static controls and estimated contacts.",
    ],
    seating100: [
      "Dining chairs",
      "splayed_wishbone_chair",
      "100 models created by RoboAssets. Seat and back assemblies on ten base structures. Rigid models with static controls and estimated contacts.",
    ],
    instruments100: [
      "Cameras",
      "zoom_field_camera",
      "100 models created by RoboAssets. Camera bodies with a range of lenses, flash units and viewfinders. Rigid models with static controls and estimated contacts.",
    ],
    workshop100: [
      "Craft tools",
      "ribbed_cabinet_scraper",
      "100 models created by RoboAssets. Hand tools with shaped handles and steel or wood working ends. Rigid models with static controls and estimated contacts.",
    ],
    appliances160: [
      "Countertop appliances",
      "pbr_dash_rapid_egg_cooker",
      "160 models of coffee makers, kettles, toasters and cookers. Includes textured GLBs, native GGG files and previews. Sizes and masses are estimated.",
    ],
    electronics160: [
      "Personal electronics",
      "pbr_satechi_slim_wireless_keypad",
      "160 models of keyboards, chargers, audio equipment and accessories. Includes textured GLBs, native GGG files and previews. Sizes and masses are estimated.",
    ],
    groceries200: [
      "Packaged groceries",
      "pbr_lawry_s_hot_seasoned_salt_3_5_oz",
      "200 models of seasonings, sauces, snacks and drinks. Includes textured GLBs, native GGG files and previews. Sizes and masses are estimated.",
    ],
    tools160: [
      "Hand tools",
      "pbr_wiha_softfinish_torxplus_screwdriver_ip9",
      "160 models of screwdrivers, pliers, hammers and cutting tools. Includes textured GLBs, native GGG files and previews. Sizes and masses are estimated.",
    ],
    bath160: [
      "Bathroom products",
      "pbr_dr_bronners_tea_tree_organic_shaving_soaps",
      "160 models of toiletries, mirrors, soap dispensers and shower storage. Includes textured GLBs, native GGG files and previews. Sizes and masses are estimated.",
    ],
    household160: [
      "Everyday household objects",
      "pbr_yamazaki_wall_mounted_magnet_board_steel",
      "160 models of organizers, cleaning tools, trays and bins. Includes textured GLBs, native GGG files and previews. Sizes and masses are estimated.",
    ],
    ikea01: [
      "IKEA 01 · Lighting, seating, tables and cups",
      "ikea_90525150",
      "200 product approximations with textured GLBs, native GGG models, previews and SKU references. Sets may show a representative piece.",
    ],
    ikea02: [
      "IKEA 02 · Glassware, cookware and planters",
      "ikea_30015123",
      "200 product approximations with textured GLBs, native GGG models, previews and SKU references. Sets may show a representative piece.",
    ],
    ikea03: [
      "IKEA 03 · Bath, organizers and racks",
      "ikea_40632015",
      "200 product approximations with textured GLBs, native GGG models, previews and SKU references. Sets may show a representative piece.",
    ],
    ikea04: [
      "IKEA 04 · Decor, candles and workstations",
      "ikea_60515789",
      "200 product approximations with textured GLBs, native GGG models, previews and SKU references. Sets may show a representative piece.",
    ],
    ikea05: [
      "IKEA 05 · Shelves, cabinets and beds",
      "ikea_s89581509",
      "200 product approximations with textured GLBs, native GGG models, previews and SKU references. Sets may show a representative piece.",
    ],
    ikea06: [
      "IKEA 06 · Outdoor furniture and kitchen equipment",
      "ikea_s29627826",
      "200 product approximations with textured GLBs, native GGG models, previews and SKU references. Sets may show a representative piece.",
    ],
    ikea07: [
      "IKEA 07 · Electronics, fittings and containers",
      "ikea_s69621554",
      "200 product approximations with textured GLBs, native GGG models, previews and SKU references. Sets may show a representative piece.",
    ],
    ikea08: [
      "IKEA 08 · Food storage, dishes and baking",
      "ikea_40605489",
      "200 product approximations with textured GLBs, native GGG models, previews and SKU references. Sets may show a representative piece.",
    ],
    ikea09: [
      "IKEA 09 · Utensils, laundry and toys",
      "ikea_40618694",
      "200 product approximations with textured GLBs, native GGG models, previews and SKU references. Sets may show a representative piece.",
    ],
    ikea10: [
      "IKEA 10 · Children’s furniture, wardrobes and sinks",
      "ikea_60621327",
      "200 product approximations with textured GLBs, native GGG models, previews and SKU references. Sets may show a representative piece.",
    ],
    ikea11: [
      "IKEA 11 · Vanities, media units and cabinetry",
      "ikea_s79629700",
      "200 product approximations with textured GLBs, native GGG models, previews and SKU references. Sets may show a representative piece.",
    ],
    ikea12: [
      "IKEA 12 · Appliances, storage systems and desks",
      "ikea_20471160",
      "190 product approximations with textured GLBs, native GGG models, previews and SKU references. Sets may show a representative piece.",
    ],
    access200: [
      "Access 200",
      "pbr_travsport_shelf",
      "200 interactive workstations and storage systems. Raise desktops, pull out baskets and open cabinets. Includes GGG, textured GLBs, previews and product references.",
    ],
    motion200: [
      "Motion 200",
      "pbr_orminge_gas",
      "200 interactive cabinets, appliances and storage units. Includes textured GLBs at rest, GGG fixtures with working hinges and slides, previews and product references.",
    ],
    objects200: [
      "Objects 200",
      "pbr_uppsta_fox_tower",
      "200 textured models of clocks, audio equipment, hardware, kitchenware, cleaning supplies and toys. Includes GLB and GGG files, product references, measurements and previews.",
    ],
    spaces200: [
      "Spaces 200",
      "pbr_varptross_linear_pendant",
      "200 new designs for workspaces, bedrooms, kitchens and patios. Includes textured GLBs, native GGG models, previews and a numbered inventory with product sources.",
    ],
    home200: [
      "Home 200",
      "pbr_arstid_pleated_lamp",
      "200 textured household models from lamps and seating to cookware and storage. Includes GLB and GGG files, product sources, measurements and previews.",
    ],
    studio200: [
      "Studio 200",
      "pbr_balloon_whisk",
      "200 textured designs across eight categories, with GLB files, native GGG models, product references, dimensions and previews. Includes both knives from Retail expansion.",
    ],
    retail: [
      "Retail expansion",
      "mustard_squeeze_bottle",
      `${format(catalog.models.filter((m) => m.supplement === "retail expansion").length)} products including electronics, tools, groceries and lab bottles with GLB and GGG files, previews and dimensions.`,
    ],
    refrigerators: [
      "Refrigerators",
      "refrigerator_french_door",
      "Ten articulated refrigerators with textured GLBs, native models, joint definitions and previews.",
    ],
    visuals: [
      "Base designs",
      "cabover_drop_side",
      `One GLB per design, with adjustable models at their default width. Includes ${format(catalog.designs.filter((m) => !m.supplement).length)} models and a CSV inventory.`,
    ],
    sizes: [
      "Additional widths",
      "jack_hand_plane_67mm",
      `${format(catalog.models.length - catalog.designs.length)} extra GLBs for ${format(catalog.designs.filter((model) => model.line).length)} adjustable designs. The default width is in Base designs.`,
    ],
    environments: [
      "Furnished environments",
      "studio_apartment",
      `${count("environment")} complete scenes with individual GLB and GGG models and a JSON index of placements.`,
    ],
    everyday: [
      "Object sets",
      "wooden_railway",
      `${count("set")} assembled collections with individual visual and native models, plus a JSON layout index.`,
    ],
    catalog: [
      "Native catalog",
      "parallel_gripper",
      `Searchable preset and reference recipes for ra.ggg.Catalog. Install RoboAssets ${catalog.version} to resolve these recipes.`,
    ],
  };
  for (const pack of catalog.downloads) {
    if (!/^objects\d{2}$/.test(pack.id)) continue;
    const models = catalog.models.filter((m) => m.supplement === pack.id);
    const families = [
      ...new Set(models.map((m) => label(m.family.replace(/^captured_/, "")))),
    ];
    const credit = models[0].product
      ? "Scanned Objects by Google Research (© Google LLC, CC BY 4.0). Some scans show retail packaging."
      : "Poly Haven props (CC0). Artist credits in inventory.csv.";
    packs[pack.id] = [
      "Object library " + pack.id.slice(-2) + " · " + families.join(", "),
      models[0].name,
      models.length +
        " adapted models with textured GLBs and rigid GGG box proxies. " +
        credit,
    ];
  }
  return (
    <section className="downloads">
      <div className="library-head">
        <h1>Downloads</h1>
        <span className="version">RoboAssets {catalog.version}</span>
      </div>
      <div className="download-grid">
        <div className="archives">
          {catalog.downloads.map((pack) => {
            const [title, image, description] = packs[pack.id];
            return (
              <article key={pack.id} className="archive">
                <img
                  src={catalog.base + image + ".webp"}
                  alt=""
                  width="180"
                  height="130"
                />
                <div>
                  <h2>{title}</h2>
                  <p>{description}</p>
                  <div className="checksum">
                    <span>SHA-256</span>
                    <code title={pack.sha256}>{pack.sha256}</code>
                    <Copy
                      value={pack.sha256}
                      title={"Copy checksum for " + title}
                    />
                  </div>
                </div>
                <a
                  className="btn"
                  aria-label={`Download ${title} ZIP · ${format(pack.bytes / 1000000)} MB`}
                  href={catalog.base + pack.file}
                  download={pack.file}
                >
                  <Download size={17} />
                  ZIP · {format(pack.bytes / 1000000)} MB
                </a>
              </article>
            );
          })}
        </div>
        <aside className="guide">
          <h2>Model origin</h2>
          <p>
            Created by RoboAssets means we built the geometry. A reference
            product identifies the object we modeled. Adapted models credit
            their original creators.
          </p>
          <p>
            See the catalog audit for individual credits and licenses. Saved
            ZIPs include origins in index.json.
          </p>
          <hr />
          <h2>File formats</h2>
          <h3>GLB</h3>
          <p>Visual meshes at rest. The glTF files use metres with Y up.</p>
          <h3>GGG</h3>
          <p>
            Native RoboAssets definitions include collision shapes, joint limits
            and interaction points. Individual downloads are self-contained.
          </p>
          <h3>JSON</h3>
          <p>
            Object names and poses in metres and radians. Layouts and GGG files
            use Z up.
          </p>
          <hr />
          <h3>Your own collection</h3>
          <p>
            Save models and layouts, then download them together from{" "}
            <Link to={{ section: "saved" }}>Saved</Link>.
          </p>
          <h3>Attribution</h3>
          <p>
            Credit RoboGoGoGo and contributors, link to the source and CC BY
            4.0, and indicate any changes. For the object library, retain the
            scan credits and source links in inventory.csv or
            object-sources.json.
          </p>
          <a
            href={repository + "/blob/main/LICENSING.md"}
            target="_blank"
            rel="noreferrer"
          >
            License details <ExternalLink size={13} />
          </a>
        </aside>
      </div>
    </section>
  );
}
