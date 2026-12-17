"""Read local observation libraries without loading cameras or inference models."""

import hashlib
import json
import re
import struct
from dataclasses import dataclass, replace
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

from . import ggg
from .exchange import import_mesh
from .scene import Place

_DIGEST = re.compile("[a-f0-9]{64}")
_VISUAL = re.compile(r"skins/([a-f0-9]{64})\.glb")
_SOURCE = "robovision/library/1"
_COLLECTION = "roboassets/collection/1"


def _local(root, name):
    path = (root / name).resolve()
    if not path.is_relative_to(root):
        raise ValueError("Observation file outside library")
    return path


def _glb(data):
    if len(data) < 20:
        raise ValueError("Truncated GLB skin")
    magic, version, size, n, kind = struct.unpack_from("<4sIII4s", data)
    if (magic, version, size, kind) != (b"glTF", 2, len(data), b"JSON") or n > len(data) - 20:
        raise ValueError("Invalid GLB skin")
    doc = json.loads(data[20 : 20 + n])
    if (
        not isinstance(doc, dict)
        or not doc.get("meshes")
        or any("uri" in item for field in ("buffers", "images") for item in doc.get(field, ()))
    ):
        raise ValueError("Expected a self-contained GLB skin")


@dataclass(frozen=True)
class Observation:
    """One appearance of an object. A single asset can have several appearances."""

    library: "ObservationLibrary"
    data: dict

    @property
    def key(self):
        return self.data["key"]

    @property
    def label(self):
        return self.data["label"]

    @property
    def track(self):
        return self.data["track"]

    @property
    def recording(self):
        return self.data["recording"]

    def record(self):
        """Return the original GGG bytes after checking the asset digest."""
        payload = self.library.catalog.record(self.key)
        if hashlib.sha256(payload).hexdigest() != self.data["sha256"]:
            raise ValueError("Observation and GGG checksum disagree")
        return payload

    @property
    def asset(self):
        return ggg.loads(self.record())

    def place(self, name=None, center=(0, 0, 0), yaw=0.0):
        """Instantiate the native model at the requested pose, in metres and radians."""
        return Place(self.track if name is None else name, self.asset, center, yaw)

    def visual(self):
        """Read verified, self-contained GLB bytes, or None for a native visual."""
        name = self.data.get("visual")
        if name is None:
            return None
        match = _VISUAL.fullmatch(name)
        if match is None:
            raise ValueError("Invalid observation skin name")
        payload = _local(self.library.root, name).read_bytes()
        if hashlib.sha256(payload).hexdigest() != match[1]:
            raise ValueError("Observation skin checksum mismatch")
        _glb(payload)
        return payload

    def skin(self):
        """Load a trusted visual for Visuals, preserving the GGG collision model."""
        data = self.visual()
        if data is None:
            return None
        model = self.asset
        if model.joints:
            raise ValueError("A rigid GLB cannot replace moving links")
        with TemporaryDirectory() as folder:
            path = Path(folder) / "skin.glb"
            path.write_bytes(data)
            imported = import_mesh(path, name="skin")
        if not np.allclose(imported.skin.bounds, model.bounds, atol=1e-5, rtol=1e-5):
            raise ValueError("GLB and GGG bounds disagree")
        return replace(imported, asset=model)


class ObservationLibrary:
    """Join searchable native asset definitions to source tracks and optional skins."""

    def __init__(self, path):
        self.root = Path(path).resolve()
        doc = json.loads(_local(self.root, "library.json").read_bytes())
        schema = doc.get("schema")
        if schema not in (_SOURCE, _COLLECTION) or not isinstance(doc.get("occurrences"), list):
            raise ValueError("Expected an observation library or collection")
        self.catalog = ggg.Catalog(_local(self.root, "catalog"))
        self._source = {}
        try:
            for row in doc["occurrences"]:
                if not isinstance(row, dict) or not all(
                    isinstance(row.get(a), str) and row[a]
                    for a in ("key", "label", "track", "recording")
                ):
                    raise ValueError("Missing observation fields")
                if not _DIGEST.fullmatch(row["recording"]) or not row["track"].isidentifier():
                    raise ValueError("Invalid observation source")
                if schema == _SOURCE:
                    row["sha256"] = row["key"].removeprefix("observed/")
                    if row["key"] != "observed/" + row["sha256"]:
                        raise ValueError("Invalid observation key")
                if not _DIGEST.fullmatch(row.get("sha256", "")):
                    raise ValueError("Invalid asset checksum")
                if "visual" in row and (
                    not isinstance(row["visual"], str) or not _VISUAL.fullmatch(row["visual"])
                ):
                    raise ValueError("Invalid observation skin name")
                identity = (row["recording"], row["track"])
                if identity in self._source:
                    raise ValueError("Duplicate observation source")
                self._source[identity] = Observation(self, row)
        except BaseException:
            self.close()
            raise

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.close()

    def close(self):
        self.catalog.close()

    def __len__(self):
        return len(self._source)

    def __iter__(self):
        return iter(self._source.values())

    def get(self, recording, track):
        return self._source[recording, track]

    def search(self, query="", *, label=None, event=None, **filters):
        """Filter source observations by label, event or native GGG capabilities."""
        keys = set(self.catalog.search(query, **filters)) if query or filters else None
        for item in self:
            if keys is not None and item.key not in keys:
                continue
            if label is not None and item.label != label:
                continue
            if event is not None and not any(
                e["event"] == event for e in item.data.get("events", ())
            ):
                continue
            yield item


def build_collection(directory, rows, *, max_records=65536):
    """Publish a new local catalog from (ID, value) pairs.

    Each pair contains a stable ID and one value. Only the selected observations
    contribute evidence and skins. Other entries are accessible via the catalog.
    """
    target = Path(directory)
    if target.exists():
        raise FileExistsError(target)
    target.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=target.parent) as tmp:
        out = Path(tmp) / "output"
        (out / "skins").mkdir(parents=True)
        occurrences = []

        def records():
            for name, value in rows:
                if isinstance(value, Observation):
                    payload = value.record()
                    ggg.loads(payload)
                    visual = value.visual()
                    if visual is not None:
                        dest = out / value.data["visual"]
                        if not dest.exists():
                            dest.write_bytes(visual)
                    occurrences.append({**value.data, "key": name})
                    yield name, payload
                else:
                    yield name, value

        ggg.build_catalog(out / "catalog", records(), max_records=max_records)
        doc = {"schema": _COLLECTION, "occurrences": occurrences}
        (out / "library.json").write_text(
            json.dumps(doc, allow_nan=False, sort_keys=True) + "\n", encoding="utf-8"
        )
        with ObservationLibrary(out):
            pass
        out.rename(target)
