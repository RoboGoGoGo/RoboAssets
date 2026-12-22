# Catalog-wide visual audit

[Download the cc843ff baseline](cc843ff.zip) for the full inventory before repairs. Extract `coverage.csv` and `summary.json`. Every preset has a preview hash, foreground check, source scope, exact preview repetition count and count of similar pairs from the geometry audit. An empty manual flag means there is no open finding recorded in the [everyday review](../daily-review.csv). It says nothing about the correctness of other designs.

| Collection | Designs | Previews including variants | Local photo candidates | Measurable pairs |
| --- | ---: | ---: | ---: | ---: |
| Products | 5,432 | 5,432 | 4,958 | 4,789 |
| Parametric | 3,408 | 8,048 | 1,559 | 1,409 |
| Simulation | 1,829 | 1,829 | 57 | 52 |
| Total | 10,669 | 15,309 | 6,574 | 6,250 |

All previews decoded and had a detectable foreground. Nineteen pairs had identical preview bytes. Some sets share a single-item preview. Inspect the listing before deciding whether models can share geometry.

Local candidates came from saved product images matched by SKU or catalog ID and images on linked source pages. A source can depict a related family or component. Some generic designs have no exact commercial counterpart. Of the designs, 4,095 lack a local match and 324 have ambiguous backgrounds or masks. The 4,640 additional widths have independent preview checks and share their default design's reference.

For measured pairs, lower mask overlap, larger aspect factors and larger median color distances help prioritize inspection. The script crops the foreground, normalizes each mask to 48 × 48 pixels and compares median foreground colors in RGB units. Viewpoint, lighting, transparent surfaces and pale materials can skew these values. They cannot certify fidelity. Check the product, variant, scale, silhouette, component count, finish and details against the source before closing a finding.

## Repeat locally

Install the project, NumPy and Pillow and prepare Studio. Supply a private JSON object mapping default IDs to image paths relative to the working directory. Omit the photo argument for a preview-only check. The archive contains no source images.

```sh
npm --prefix studio run prepare:catalog
python examples/audit_visuals.py --photos photos.json --output visual-coverage.zip
```
