import { unzlibSync, strFromU8, strToU8 } from "fflate";

export const finishes = {
  matte: { roughness: 0.85, metal: 0 },
  satin: { roughness: 0.44, metal: 0 },
  gloss: { roughness: 0.12, metal: 0 },
  metal: { roughness: 0.27, metal: 0.93 },
};
export type Surface = { color?: string; finish?: keyof typeof finishes };
export type Edits = {
  scale: number;
  surfaces: Record<string, Surface>;
  friction: Record<string, number>;
};
export const stock: Edits = { scale: 1, surfaces: {}, friction: {} };

export function physicalChanges(edits?: Edits) {
  return (
    !!edits && (edits.scale !== 1 || Object.keys(edits.friction).length !== 0)
  );
}

export function surfaceFor(edits: Edits, part: string): Surface {
  return { ...edits.surfaces[""], ...edits.surfaces[part] };
}

// Start from the native file. Loading an optional robot rig remaps links
// for the viewer and those remapped links do not belong in the GGG model.
export function editedGGG(native: Uint8Array, edits: Edits) {
  const inline = JSON.parse(strFromU8(unzlibSync(native.subarray(6))));
  const model = inline.asset;
  const k = edits.scale;
  const resize = (values: number[]) => values.map((x) => x * k);
  for (const part of model.parts) {
    if (k !== 1) {
      part.center = resize(part.center);
      part.size = resize(part.size);
      part.bevel *= k;
      if (part.profile) part.profile = part.profile.map(resize);
      part.mass *= k ** 3;
      delete part.mass_source;
    }
    if (part.collision && Object.hasOwn(edits.friction, part.name)) {
      if (["roboassets/1", "roboassets/2"].includes(inline.schema))
        inline.schema = "roboassets/3";
      part.friction = edits.friction[part.name];
      part.material = {
        ...part.material,
        name: part.material?.name ?? "custom",
        friction: {
          source: "estimated",
          reference: "",
          value: part.friction,
          uncertainty: null,
        },
      };
    }
    if (!part.visible) continue;
    const { color, finish } = surfaceFor(edits, part.name);
    if (finish) Object.assign(part.finish, finishes[finish]);
    if (color)
      part.finish.rgb = [1, 3, 5].map((i) =>
        parseInt(color.slice(i, i + 2), 16),
      );
  }
  if (k !== 1) {
    for (const joint of model.joints) {
      joint.handle = resize(joint.handle);
      if (joint.pivot) joint.pivot = resize(joint.pivot);
      else joint.travel *= k;
    }
    if (model.radial) {
      model.radial.foot *= k;
      model.radial.sections = model.radial.sections.map(resize);
    }
  }
  return strToU8(JSON.stringify({ schema: "ggg/1", inline }));
}
