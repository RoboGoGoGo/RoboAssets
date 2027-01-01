import type { ModelInfo } from "./modelInfo";

export function PackageSummary({
  info,
  physical,
}: {
  info?: ModelInfo;
  physical?: boolean;
}) {
  if (info?.state !== "packaged") return null;
  const palette = info.color + " and " + info.accent_color;
  return (
    <p className="package-summary">
      <span
        className="package-colors"
        role="img"
        aria-label={"Model colors " + palette}
        title={palette}
      >
        <i style={{ backgroundColor: info.color }} />
        <i style={{ backgroundColor: info.accent_color }} />
      </span>
      {info.brand} · One {info.shape}
      {physical && (
        <>
          <br />
          {info.mass_g} g (est.)
          {info.grip_width_mm !== undefined &&
            " · " + +info.grip_width_mm.toFixed(1) + " mm grip span"}
        </>
      )}
    </p>
  );
}
