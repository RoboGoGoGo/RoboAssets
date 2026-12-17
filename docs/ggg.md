# GGG/1 binary asset standard

GGG/1 stores a reusable object, a collection of records or an index over related packs. All three have the extension `.ggg`. A simulation resolves the objects it needs before stepping. Physics, rendering and controllers continue to use `Asset` and `Place`. World checkpoints have their own format.

## Choose a representation

| Use | API | Dependencies at read time |
| --- | --- | --- |
| Default stock object | `ggg.recipe(design="cup")` | Installed design |
| Functional appliance | `ggg.recipe(reference="microwave")` | Installed annotated reference |
| Parameterized design | `ggg.recipe(design="dispensers/soap_pump", width_mm=78)` | Installed product line |
| Custom geometry | `ggg.dumps(model, inline=True)` | Native model decoder |
| Flat keyed pack | `ggg.pack(path, rows)` | Reader and any requested design |
| Searchable directory | `ggg.build_catalog(path, rows)` | Index for search, matching packs and designs for loading |

`ra.export` writes default presets and annotated references as pinned recipes when their definitions match exactly. Other objects fall back to inline storage. Use `ggg.recipe` explicitly to keep a variant compact. `ra.import_asset` reads a standalone GGG record. `ggg.loads` also accepts the editable text from `ggg.to_text`. A text record has schema `ggg/1` and exactly one of `design`, `reference` or `inline`. Remove an old `sha256` before deliberately changing the recipe and regenerate a pin before sharing.

```python
from pathlib import Path
from roboassets import ggg

record = ggg.recipe(reference="cooling_fan", color="#417694", tags=["desk"])
Path("fan.ggg").write_bytes(record)
print(ggg.to_text(record))
```

Recipes with `pin=True`, the default, validate the expanded definition against a SHA-256 digest. Use `pin=False` for bulk generation when the installed catalog is controlled separately. This defers construction and design-specific parameter checks until resolution. Unpinned definitions can change after catalog upgrades. Catalog creation derives a semantic profile for each template and fidelity. It does not validate every variation by simulating it. Preserve the runtime version alongside reproducibility-critical experiments.

Inline encoding carries the native parts, geometry, joint definitions and annotations. Powered circuits, material solvers and controllers still use the installed runtime. External visual skins, arbitrary program code, live state, textures and compiled GPU buffers are outside GGG/1. A pin checks data, not simulator code or authorship.

## Publish and query

Each row is a pair of a stable ID and either binary GGG bytes or an `Asset`. IDs are 1 to 1,024 ASCII bytes with slash-separated segments. Each segment matches `[a-z0-9][a-z0-9_@.-]*`. Recommended structure is a namespace, domain, family, object and optional variant. IDs address logical objects, independent of the file layout. The default publication uses `core/design/<family>/<name>` and `core/reference/<name>`.

```python
from roboassets import ggg

ggg.build_catalog("objects")
with ggg.Catalog("objects") as c:
    print(c.children("core/design"))
    print(c.count("core/reference/"))
    print(c.matches("heat food", fidelity="L2"))
    print(c.clusters("heat food"))
    key = next(c.search(state="burner.watts"))
    print(key, c.describe(key), c.pack_path(key))
    binary = c.record(key)
    model = c[key]
```

`children` counts immediate path components. `count` and `keys` use literal prefixes. `key_at` uses a zero-based sorted position that can change between publications. `search` yields sorted IDs and `matches` returns their count. `describe` returns a copy of the indexed profile. `pack_path` identifies the backing pack for selective transfer. Transfer the index with the selected packs and preserve their original filenames. Lookup of a missing pack fails only when that payload is requested.

| Field | Meaning |
| --- | --- |
| `name`, `family`, `environment` | Source name, catalog family and intended setting |
| `role`, `effect` | Task role such as `cooking` and specific result such as `airflow` |
| `interaction`, `mechanism` | Action verbs and joint types |
| `motion`, `fidelity`, `behavior` | Free, fixed or articulated motion, L0–L3 and runtime behavior |
| `material`, `component` | Physical material names and reusable constituents |
| `state` | Observable alias mapped to its unit. A filter matches the alias |
| `tag` | Author keywords. Up to 32 tags of 1–64 lowercase letters, digits, underscores or hyphens, starting with a letter or digit |
| `cluster` | Fidelity, motion and role, effect, behavior or rigid family |

Search tokenizes lowercase ASCII words and digits. All requested words must occur in the profile, including [curated synonyms](../src/roboassets/data/semantics.json). All supplied field filters must match exactly. This is a controlled vocabulary. For example, `role="cooking"` describes purpose. `state="burner.watts"` selects models with a specific observable. These fields make no claim that food will actually cook or a robot can reach a control. Tags are record metadata. Use `record` to carry them through redistribution. Resolving an `Asset` and exporting it again drops catalog tags.

The publisher groups objects by their simulation level and motion. Functional objects use the most specific known role, effect or behavior. Rigid objects use the design family. A group can span several packs if it exceeds `max_records` (65,536 by default). The catalog order is independent of these groups. Publishing uses temporary SQLite storage to sort input on disk. The reader uses memory maps and the standard library. Provide a new destination for each publication. Build on the same filesystem as the destination. A flat pack accepts `presorted=True` for strictly increasing IDs and bypasses the sort.

## Binary layout

All integers are unsigned little-endian. All lengths count bytes. Text is UTF-8. CRC means the unsigned result of `zlib.crc32`, with initial value zero. Compression uses zlib streams. Unknown versions or flag bits are unsupported.

### Standalone record

```text
47 47 47 01 | kind:u8 | flags:u8 | payload | optional digest:32 | CRC:u32
```

The CRC covers all preceding bytes, starting at the magic. Kind is ASCII `D` for design, `R` for reference or `I` for inline. The digest is present if bit 0 is set.

A design or reference starts with a u16 byte count and the nonempty source ID. The following fields occur in this order when their flag is set.

| Bit | Field |
| --- | --- |
| 1 | Fidelity level as u8, 0–3 |
| 2 | Positive uniform scale as IEEE 754 binary64 |
| 3 | Width in millimetres as u32 |
| 4 | Three sRGB bytes, red first |
| 5 | Remaining parameters and optional tags as one JSON object occupying the rest of the payload |

Parameters follow `create` or `reference`. Names may occur only once. The extension can encode fractional RGB arrays, a finish, label language and text, part selection and supported cabinet dimensions. Width, depth and height use metres unless named `width_mm`. Scale is dimensionless. Native geometry uses metres, seconds, kilograms and radians with Z up.

Inline records must use flags 1. The payload is a compressed native `Asset.dumps()` document, capped at 16 MiB after inflation. Digest input is the UTF-8 native serialization, one LF and a compact, sorted-key JSON value. That value is the matching powered, garment or food parameter record when the behavior requires it, otherwise `null`. See the [reference codec](../src/roboassets/ggg.py) for the native Python number serialization. A different implementation must reproduce those bytes to verify pins.

### Decoder test vector

The following standalone record is 34 bytes. It uses the same fan, scale and color as the [homepage example](../README.md#save-inspect-and-reload-one-object) with `pin=False` so its bytes are independent of changes to the installed fan geometry. This example lets a reader verify the framing, endianness and CRC without installing RoboAssets.

```python
import struct
import zlib

record = bytes.fromhex(
    "47 47 47 01 52 14 0b 00 "           # GGG/1, R, flags, ID length
    "63 6f 6f 6c 69 6e 67 5f 66 61 6e "  # cooling_fan
    "9a 99 99 99 99 99 f1 3f "           # scale
    "38 6a 91 "                          # RGB
    "20 f2 fb 5a"                        # CRC32
)
assert len(record) == 34
assert zlib.crc32(record[:-4]) == int.from_bytes(record[-4:], "little")
magic, kind, flags, length = struct.unpack_from("<4scBH", record)
assert (magic, kind, flags, length) == (b"GGG\x01", b"R", 0x14, 11)
end = 8 + length
assert record[8:end].decode("utf-8") == "cooling_fan"
assert struct.unpack_from("<d3B", record, end) == (1.1, 56, 106, 145)
```

Flags `0x14` select bits 2 and 4. Bit 0 is clear, so the CRC immediately follows the color. The equivalent call is `ggg.recipe(reference="cooling_fan", scale=1.1, color="#386A91", pin=False)`. With the default pin, the flags become `0x15`, the 32-byte digest follows the color, and the CRC must be recomputed over all 62 preceding bytes.

### Pack and catalog index

Both use this header followed by compressed blocks and a trailing directory.

```text
47 47 47 01 | kind:u8 | directory_offset:u64 | directory_CRC:u32
```

Kind is ASCII `P` for an independent pack or `C` for the root file `index.ggg`. The directory CRC covers all bytes from its offset to EOF. In a root file the directory begins with a u32 length and that many bytes of zlib-compressed JSON. Its `packs` array lists the directory CRC of each numbered pack, starting at `000000.ggg`. Its `profiles` array stores triples of profile fields, match count and sorted root block numbers containing that profile. The current reader caps inflated semantic metadata at 64 MiB. Keep tags categorical and share profiles across variations.

The rest of either directory contains sorted entries until EOF. Each entry has the block offset (u64), row count (u32), CRC of the compressed block (u32), first ID length (u16) and first ID. The next offset or directory offset ends the compressed block. Blocks contain up to 128 sorted rows. A pack also closes a block after it reaches 256 KiB before compression. Packed record bodies have a 16 MiB limit.

```text
ID_length:u16 | body_length:u32 | ID | body
```

A pack row carries the standalone record without its four-byte magic and trailing CRC. A root row carries a pack number and a profile number, both u32. Root pages hold 128 rows except the final page. Sparse ID lookup uses binary search. A semantic query first matches profiles, then decompresses only the indicated ID pages. Counting needs no page reads. A reader keeps at most four open child packs and four decoded blocks per open file. Small resolved records share a separate bounded cache of 128 models. Close readers with a context manager. Each worker should use its own reader.

## Reproduce the scale check

```sh
python examples/ggg_scale.py objects --build --flat --fixed
python examples/ggg_scale.py objects
```

The [example](../examples/ggg_scale.py) generates one million distinct scale recipes across all preset IDs and annotated references. It compares capability clustering, a single ordered pack and a fixed partition every 10,000 IDs. On one local Linux run the clustered catalog occupied 13.4 MB across 206 packs and an index. Opening the index took about 20 ms and added roughly 18 MiB to process RSS. Counting turn-adjustable air movers took about 1.5 ms. The median of 1,000 random binary record reads was 122 µs. The flat pack used 9.6 MB and took 39 µs per random read. All 1,557 functional heating matches used one clustered file or four fixed files.

These local measurements include no network transfer. They use a warm filesystem, exclude package import and do not measure physics throughput. The million records share procedural templates. Independent inline geometry, high-cardinality tags and large textures have different storage costs. Simultaneous world state scales separately.
