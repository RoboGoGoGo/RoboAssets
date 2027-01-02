import metadata from "../data/kitchen-items.json" with { type: "json" };
import catalog from "../data/catalog-items.json" with { type: "json" };

export type ModelInfo = {
  design?: string;
  shape?: string;
  color?: string;
  accent_color?: string;
  brand?: string;
  label?: string;
  state?: string;
  nominal_ml?: number;
  interior_ml?: number;
  eye_mm?: number;
  jaw_gap_mm?: number;
  units_per_pack?: number;
  die?: {
    hole_count: number;
    bore_mm?: number;
    square_mm?: number;
    cleaner_teeth?: number;
    inside_mm: number;
    thickness_mm: number;
  };
  basket?: {
    diameter_mm: number;
    wire_mm: number;
    strands_per_half: number;
    travel_deg?: number;
    heel_travel_mm?: number;
  };
  wires?: {
    loops: number;
    diameter_mm: number;
    length_mm: number;
    crown_mm: number[];
    axis: number[];
  };
  blade?:
    | { diameter_mm: number; thickness_mm: number; center_mm: number[] }
    | {
        width_mm: number;
        drop_mm?: number;
        slot_mm: number[];
        center_mm: number[];
        pull_axis: number[];
      };
  mechanism?: {
    joint: string;
    paired_with?: string;
    travel_mm?: number;
    open_gap_mm?: number;
    basket_travel_mm?: number;
    withdrawal_deg?: number;
    arms?: string[];
    fidelity: string;
    travel_rad: number;
    lift_mm?: number;
    axis?: number[];
    pivot_mm?: number[];
    spring_return: boolean;
  };
  rim_center_mm?: number[];
  rim_normal?: number[];
  model: string;
  family: string;
  object_type: string | null;
  size_mm: number[];
  size_source: string;
  mass_g: number;
  mass_source: string;
  grip_sites?: string[];
  grip_width_mm?: number;
  grip_height_mm?: number;
  grip_points_mm?: number[][];
  movable: boolean;
  materials: string[];
  interactions: string[];
  example?: { name: string; source: string };
  scan?: {
    name: string;
    source: string;
    credit: string;
    license: string;
    license_url: string;
    pack: string;
    contact: string;
    sha256: string;
  };
  cookware?: {
    sku: string;
    burner_x_m: number;
    diameter_mm: number;
    opening_mm: number;
    rim_height_mm: number;
    floor_height_mm: number;
    flat_diameter_mm: number;
    depth_mm: number;
    interior_ml: number;
  };
};
export const stockInfo: Record<string, ModelInfo> = metadata;
export const modelInfo: Record<string, ModelInfo> = { ...catalog, ...metadata };

export function capacity(info?: ModelInfo, scale = 1) {
  if (!info?.interior_ml) return null;
  const volume = +(info.interior_ml * scale ** 3).toFixed(1);
  if (info.object_type === "soup_ladle")
    return scale === 1
      ? `${volume} ml to the level rim · ${info.eye_mm} mm hanging hole`
      : `${volume} ml to the scaled rim`;
  if (!info.nominal_ml) return null;
  return scale === 1
    ? `${info.nominal_ml} ml rated · ${volume} ml to the modeled rim`
    : `${volume} ml to the scaled rim`;
}
