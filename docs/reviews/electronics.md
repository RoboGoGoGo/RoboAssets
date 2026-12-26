# Electronics review

[46 archived candidates](http://localhost:3019/?category=electronics&reuse=archive&feature=electronics_review) · [149 active candidates](http://localhost:3019/?category=electronics&feature=electronics_review) · [All 2,764 presets](electronics.csv)

**No releases changed.** All 1,599 archived designs still have an open issue. The Electronics shortlist selects working devices with a promising preview for closer inspection. It confers no photorealism or grasp certification. Each electronics detail page shows its visual finding alongside any earlier review.

## Operation

| Scope | Designs | With Studio controls | Selectable on the model | Panel only | No device controls |
| --- | ---: | ---: | ---: | ---: | ---: |
| [Active](http://localhost:3019/?category=electronics) | 645 | 516 | 158 | 358 | 129 |
| [Archive](http://localhost:3019/?category=electronics&reuse=archive) | 1,599 | 1,455 | 1,162 | 293 | 144 |
| Total | 2,244 | 1,971 | 1,320 | 651 | 273 |

The additional 520 widths bring the inventory to 2,764 presets. Each passed the native placement, motion or reset check appropriate to its motion class. The Studio audit exercised 17,484 declared actions across 2,387 presets, individually and in sequence. It checked finite state, output, node names and pose bounds. The remaining 377 presets include packaging, passive accessories, optical equipment and components without standalone tasks.

- Enter an amount in cents on the [card terminal](http://localhost:3019/?id=card_terminal) and select **OK**. The display shows a simulated payment. The [label maker](http://localhost:3019/?id=label_maker) accepts characters, deletion and printing.
- On the [Trio](http://localhost:3019/?id=pbr_satechi_qi2_trio_wireless_charging_pad), select a pad to connect a simulated battery. Stop disconnects it. Reconnect to resume. Each charger tracks one virtual load. The [cell charger](http://localhost:3019/?id=camera_cell_charger_120mm) lights its indicator bank while charging.
- Run an [archived fan](http://localhost:3019/?reuse=archive&id=tripod_propeller_fan), change speed and stop. The blades rotate about the hub in Studio. Its native collider stays rigid.
- The [FADO globe](http://localhost:3019/?id=pbr_fado_globe) and [FADO / KAJPLATS kit](http://localhost:3019/?id=ikea_s29654971) have identical GLB and preview hashes. Only the kit includes simulated color selection. Both remain active under the IKEA visibility rule.

These are local task states with illustrative rates. Unmarked controls use simulated assignments. A binding means Studio can pick that part. It does not imply a physical switch, calibrated sensor or working firmware. Camera, audio, network, storage, printing and payment actions update local state without external I/O. Clock hands on rigid models remain fixed. Use scene capture to check whether an action changes the image as well as the recorded state. In particular, a panel readout alone is insufficient evidence of a visible VLA transition.

## Visual review

I inspected the published preview sheets for every design and additional width, grouping siblings together. I compared 414 designs with locally saved reference images, including 320 active and 94 archived. The [reference log](electronics-photos.csv) contains 413 distinct image hashes. The generic lamp and the ÅRSTID model share one reference image. The other 1,830 designs received a preview review only. A single thumbnail comparison cannot establish exact SKU identity, hidden surfaces, texture registration, color under scene lighting or contact geometry.

| Review outcome | Active | Archived |
| --- | ---: | ---: |
| Promising for closer inspection | 162 | 56 |
| Repeated grid variants | 0 | 1,400 |
| Simplified, mismatched or unresolved appearance | 476 | 123 |
| Retail packaging | 7 | 20 |

Of the 56 archived candidates, [44 working devices need grasp repairs](http://localhost:3019/?category=electronics&reuse=grasp&feature=electronics_review). Start with the [barcode scanner](http://localhost:3019/?reuse=grasp&id=pbr_barcode_scanner) and [JBL speaker](http://localhost:3019/?reuse=grasp&id=scan_jbl_charge_speaker_portable_wireless_wired_green). The [two working drives](http://localhost:3019/?category=electronics&reuse=review&feature=electronics_review) need a product comparison. Ten other promising designs have no device actions. Seven have grasp findings, two are similar cartridge previews and one is a tripod awaiting product review.

Examples of unresolved fidelity issues include the repeated controller shells, the same rectangular housing on different camera lights, and missing driver or grille details on speaker products. Seven scans have flat blue display areas. All 27 packaged products remain non-operating props, including seven visible in Active. Inspect full-size renders from several angles against the exact source before using any candidate for close-range training.

## Reproduce the checks

With the prepared Studio catalog, Python dependencies and RoboPhysics available, run the following from the module root.

```sh
mkdir -p build/electronics
(cd studio && node --experimental-strip-types scripts/audit-operations.mjs --electronics) > build/electronics/all.jsonl
python examples/audit_electronics.py build/electronics/all.jsonl > build/electronics/report.csv
diff docs/reviews/electronics.csv build/electronics/report.csv
python -m pytest -q tests/test_functionality.py
(cd studio && node --experimental-strip-types --test --test-isolation=none tests/devices.test.mjs)
```

The report joins the [manual visual findings](../../studio/data/electronics-review.json) to current packet hashes, simulation results and button bindings. Filter on `id == design` to count each design once. The script reuses the recorded visual assessments. Revisit any changed preview or model before updating the evidence. See the [active catalog audit](functionality.md) for the separate release-wide checks.
