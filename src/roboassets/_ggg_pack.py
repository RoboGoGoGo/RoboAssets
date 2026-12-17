"""Two-level sorted GGG indexes with compressed leaves and bounded reader caches."""

import json
import mmap
import re
import struct
import zlib
from bisect import bisect_left, bisect_right
from collections import Counter, OrderedDict
from copy import deepcopy
from itertools import chain, islice
from pathlib import Path
from tempfile import TemporaryDirectory

_HEADER = struct.Struct("<5sQI")  # magic, directory offset, directory CRC
_ENTRY = struct.Struct("<QIIH")  # offset or shard number, count, child CRC, first key length
_LOCATOR = struct.Struct("<II")
_ROW = struct.Struct("<HI")
_PACK = b"GGG\x01P"
_ROOT = b"GGG\x01C"
_ID = re.compile(r"[a-z0-9][a-z0-9_@.-]*(?:/[a-z0-9][a-z0-9_@.-]*)*")
_MAX_BLOCK = 17 << 20


def _records(rows):
    from .ggg import _body, dumps
    from .model import Asset

    for key, record in rows:
        if not isinstance(key, str) or len(key) > 1024 or not _ID.fullmatch(key):
            raise ValueError(f"Invalid GGG ID {key!r}")
        if isinstance(record, Asset):
            record = dumps(record)
        if not isinstance(record, bytes):
            raise TypeError("Expected a binary GGG record or Asset")
        body = _body(record)
        if len(body) > 16 << 20:
            raise ValueError("GGG packed record exceeds 16 MiB")
        yield key.encode(), body


def _ordered(rows, presorted):
    if presorted:
        last = b""
        for key, body in _records(rows):
            if key <= last:
                raise ValueError("Expected strictly increasing GGG IDs")
            last = key
            yield key, body
        return
    # A temporary on-disk sort keeps arbitrary input order out of the runtime.
    import sqlite3

    db = sqlite3.connect("")
    try:
        db.execute("CREATE TABLE entries (id BLOB PRIMARY KEY, body BLOB) WITHOUT ROWID")
        db.executemany("INSERT INTO entries VALUES (?,?)", _records(rows))
        yield from db.execute("SELECT id, body FROM entries ORDER BY id")
    except sqlite3.IntegrityError as e:
        raise ValueError("Duplicate GGG ID") from e
    finally:
        db.close()


def _finish(out, magic, index):
    offset = out.tell()
    crc = zlib.crc32(index)
    out.write(index)
    out.seek(0)
    out.write(_HEADER.pack(magic, offset, crc))
    return crc


def _write(path, records, metadata=None):
    index = bytearray()
    block = bytearray()
    total = count = 0
    first = low = None
    with path.open("xb") as out:
        out.seek(_HEADER.size)

        def flush():
            compressed = zlib.compress(block, 1)
            index.extend(_ENTRY.pack(out.tell(), count, zlib.crc32(compressed), len(low)))
            index.extend(low)
            out.write(compressed)
            block.clear()

        for key, body in records:
            if not count:
                low = key
            if first is None:
                first = key
            block.extend(_ROW.pack(len(key), len(body)))
            block.extend(key)
            block.extend(body)
            total += 1
            count += 1
            if count == 128 or len(block) >= 256 * 1024:
                flush()
                count = 0
        if count:
            flush()
        if not total:
            raise ValueError("Empty GGG pack")
        if metadata is not None:
            meta = json.dumps(metadata, separators=(",", ":")).encode()
            if len(meta) > 64 << 20:
                raise ValueError("GGG semantic directory exceeds 64 MiB")
            blob = zlib.compress(meta, 3)
            index = struct.pack("<I", len(blob)) + blob + index
        return first, total, _finish(out, _PACK if metadata is None else _ROOT, index)


def _cluster(dest, rows, limit):
    import sqlite3

    from ._semantics import describe_body

    profiles = []
    ids = {}

    def prepare():
        for key, body in _records(rows):
            token, info = describe_body(body)
            pid = ids.setdefault(token, len(profiles))
            if pid == len(profiles):
                profiles.append([info, 0, []])
            profiles[pid][1] += 1
            yield key, info["cluster"], pid, body

    # Use a temporary database for the two sort orders. The reader needs no database.
    db = sqlite3.connect("")
    try:
        db.execute(
            "CREATE TABLE entries(id BLOB PRIMARY KEY, cluster TEXT, profile INTEGER, body BLOB) WITHOUT ROWID"
        )
        db.executemany("INSERT INTO entries VALUES(?,?,?,?)", prepare())
        # Assign reproducible profile numbers even when the input is shuffled.
        order = [ids[t] for t in sorted(ids)]
        remap = {old: new for new, old in enumerate(order)}
        profiles[:] = [profiles[i] for i in order]
        db.execute("CREATE INDEX grouping ON entries(cluster,id)")
        packs = []
        routes = {}
        for (cluster,) in db.execute("SELECT DISTINCT cluster FROM entries ORDER BY cluster"):
            starts = []
            base = len(packs)
            records = db.execute(
                "SELECT id,body FROM entries WHERE cluster=? ORDER BY id", (cluster,)
            )
            for head in records:
                group = chain((head,), islice(records, limit - 1))
                first, _, crc = _write(dest / f"{len(packs):06d}.ggg", group)
                starts.append(first)
                packs.append(crc)
            routes[cluster] = (base, starts)

        def locators():
            for i, (key, cluster, pid) in enumerate(
                db.execute("SELECT id,cluster,profile FROM entries ORDER BY id")
            ):
                pid = remap[pid]
                base, starts = routes[cluster]
                pages = profiles[pid][2]
                # A locator row is at most 1038 bytes. Every full page holds 128.
                if not pages or pages[-1] != i // 128:
                    pages.append(i // 128)
                yield key, _LOCATOR.pack(base + bisect_right(starts, key) - 1, pid)

        _write(dest / "index.ggg", locators(), {"packs": packs, "profiles": profiles})
    except sqlite3.IntegrityError as e:
        raise ValueError("Duplicate GGG ID") from e
    finally:
        db.close()


def _publish(path, rows, presorted, limit):
    target = Path(path)
    if target.exists():
        raise FileExistsError(target)
    with TemporaryDirectory(dir=target.parent) as workspace:
        dest = Path(workspace) / "output"
        if limit is None:
            records = _ordered(rows, presorted)
            try:
                _write(dest, records)
            finally:
                records.close()
        else:
            dest.mkdir()
            _cluster(dest, rows, limit)
        dest.rename(target)


def pack(path, rows, *, presorted=False):
    """Write one independent pack of (ID, Asset or GGG bytes) pairs."""
    _publish(path, rows, presorted, None)


def _defaults():
    from .ggg import recipe
    from .library import search
    from .reference import REFERENCES

    for entry in search():
        yield f"core/design/{entry.family}/{entry.name}", recipe(design=entry.name)
    for name in REFERENCES:
        yield f"core/reference/{name}", recipe(reference=name)


def build_catalog(path, rows=None, *, max_records=65536):
    """Cluster by capability. Split a cluster only when it exceeds max_records."""
    if type(max_records) is not int or not 1 <= max_records <= 0xFFFFFFFF:
        raise ValueError("Invalid GGG pack capacity")
    _publish(path, _defaults() if rows is None else rows, False, max_records)


def _decode(raw, count):
    keys = []
    bodies = []
    pos = 0
    for _ in range(count):
        if pos + _ROW.size > len(raw):
            raise ValueError("Truncated GGG block")
        k, n = _ROW.unpack_from(raw, pos)
        pos += _ROW.size
        key = raw[pos : pos + k]
        if not key or (keys and key <= keys[-1]) or n < 2:
            raise ValueError("Invalid GGG block")
        keys.append(key)
        bodies.append(raw[pos + k : pos + k + n])
        pos += k + n
    if pos != len(raw):
        raise ValueError("Invalid GGG block size")
    return keys, bodies


class Catalog:
    """Read a catalog directory or a single pack by stable ID or sorted position."""

    def __init__(self, path):
        self.path = Path(path)
        self._root = self.path.is_dir()
        file = self.path / "index.ggg" if self._root else self.path
        with file.open("rb") as f:
            if f.seek(0, 2) < _HEADER.size:
                raise ValueError("Truncated GGG header")
            self._data = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)
        self._cache = OrderedDict()
        self._packs = OrderedDict()
        try:
            self._index()
        except BaseException:
            self.close()
            raise

    def _index(self):
        magic, start, self._crc = _HEADER.unpack_from(self._data)
        if magic != (_ROOT if self._root else _PACK) or not _HEADER.size <= start < len(self._data):
            raise ValueError("Invalid GGG index header")
        index = self._data[start:]
        if zlib.crc32(index) != self._crc:
            raise ValueError("GGG index checksum mismatch")
        if self._root:
            from .ggg import _inflate

            n = int.from_bytes(index[:4], "little")
            meta = json.loads(_inflate(index[4 : 4 + n], 64 << 20))
            self._profiles = meta["profiles"]
            self._pack_checks = meta["packs"]
            index = index[4 + n :]
        self._keys = []
        self._starts = []
        self._offsets = []
        self._checks = []
        pos = total = 0
        while pos < len(index):
            if pos + _ENTRY.size > len(index):
                raise ValueError("Truncated GGG index")
            offset, count, crc, n = _ENTRY.unpack_from(index, pos)
            pos += _ENTRY.size
            key = index[pos : pos + n]
            pos += n
            if (
                not count
                or not n
                or pos > len(index)
                or n > 1024
                or (self._keys and key <= self._keys[-1])
                or count > 128
                or not _HEADER.size <= offset < start
                or (self._offsets and offset <= self._offsets[-1])
            ):
                raise ValueError("Invalid GGG index entry")
            self._keys.append(key)
            self._starts.append(total)
            self._offsets.append(offset)
            self._checks.append(crc)
            total += count
        if not total or (self._root and sum(p[1] for p in self._profiles) != total):
            raise ValueError("Invalid GGG catalog size")
        self._starts.append(total)
        self._offsets.append(start)

    def __len__(self):
        return self._starts[-1]

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.close()

    def close(self):
        for child in self._packs.values():
            child.close()
        self._packs.clear()
        self._cache.clear()
        self._data.close()

    def _child(self, i):
        from .ggg import _inflate

        if self._data.closed:
            raise ValueError("Closed GGG catalog")
        if i in self._cache:
            self._cache.move_to_end(i)
            return self._cache[i]
        n = self._starts[i + 1] - self._starts[i]
        raw = self._data[self._offsets[i] : self._offsets[i + 1]]
        if zlib.crc32(raw) != self._checks[i]:
            raise ValueError("GGG block checksum mismatch")
        child = _decode(_inflate(raw, _MAX_BLOCK), n)
        if child[0][0] != self._keys[i]:
            raise ValueError("GGG block does not match pack")
        self._cache[i] = child
        if len(self._cache) > 4:
            self._cache.popitem(last=False)
        return child

    def _open_pack(self, n):
        if n not in self._packs:
            if n >= len(self._pack_checks):
                raise ValueError("Invalid GGG pack number")
            child = Catalog(self.path / f"{n:06d}.ggg")
            if child._root or child._crc != self._pack_checks[n]:
                child.close()
                raise ValueError("GGG pack does not match catalog")
            self._packs[n] = child
            if len(self._packs) > 4:
                self._packs.popitem(last=False)[1].close()
        self._packs.move_to_end(n)
        return self._packs[n]

    def _rank(self, key):
        i = bisect_right(self._keys, key) - 1
        if i < 0:
            return 0
        if self._keys[i] == key:
            return self._starts[i]
        child = self._child(i)
        return self._starts[i] + bisect_left(child[0], key)

    def _at(self, position):
        if not 0 <= position < len(self):
            raise IndexError(position)
        i = bisect_right(self._starts, position) - 1
        child = self._child(i)
        j = position - self._starts[i]
        return (child[0][j], child[1][j])

    def key_at(self, position):
        """Return the ID at a zero-based sorted position without building geometry."""
        return self._at(position)[0].decode()

    def count(self, prefix=""):
        """Count matching IDs by binary search on the prefix boundaries."""
        if not prefix:
            return len(self)
        key = prefix.encode()
        return self._rank(key + b"\xff") - self._rank(key)

    def keys(self, prefix=""):
        """Iterate matching IDs in lexical order without resolving any assets."""
        query = prefix.encode()
        for i in range(self._rank(query), len(self)):
            key = self._at(i)[0]
            if not key.startswith(query):
                break
            yield key.decode()

    def children(self, path=""):
        """Count each immediate child using the sorted index, skipping whole subtrees."""
        prefix = (path.rstrip("/") + "/").encode() if path else b""
        i = self._rank(prefix)
        counts = {}
        while i < len(self):
            key = self._at(i)[0]
            if not key.startswith(prefix):
                break
            name = key[len(prefix) :].split(b"/", 1)[0]
            full = prefix + name
            # A leaf ID and similarly named branch can be separated by e.g. "a-b".
            if key == full:
                end = i + 1
            else:
                end = self._rank(full + b"/\xff")
            child = name.decode()
            counts[child] = counts.get(child, 0) + (end - i)
            i = end
        return counts

    def __iter__(self):
        return self.keys()

    def _find(self, key):
        query = key.encode()
        position = self._rank(query)
        if position < len(self):
            found, body = self._at(position)
            if found == query:
                return body
        raise KeyError(key)

    def pack_path(self, key):
        """Locate a backing file in this snapshot without opening the pack."""
        body = self._find(key)
        if not self._root:
            return self.path
        number, _ = _LOCATOR.unpack(body)
        return self.path / f"{number:06d}.ggg"

    def record(self, key):
        """Extract standalone bytes without constructing the Asset."""
        from .ggg import _frame

        body = self._find(key)
        if self._root:
            pack, _ = _LOCATOR.unpack(body)
            return self._open_pack(pack).record(key)
        return _frame(body)

    def describe(self, key):
        """Read semantic fields without accessing a catalog's geometry packs."""
        if self._root:
            _, pid = _LOCATOR.unpack(self._find(key))
            return deepcopy(self._profiles[pid][0])
        from ._semantics import describe_body

        return deepcopy(describe_body(self._find(key))[1])

    def _matching(self, query, filters):
        from ._semantics import matching

        if not self._root:
            raise ValueError("Semantic search requires a catalog directory")
        return matching(self._profiles, query, filters)

    def clusters(self, query="", **filters):
        """Return semantic cluster sizes without opening payload files."""
        counts = Counter()
        for i in self._matching(query, filters):
            profile, count, _ = self._profiles[i]
            counts[profile["cluster"]] += count
        return dict(sorted(counts.items()))

    def matches(self, query="", **filters):
        """Count matches using just the semantic directory."""
        return sum(self._profiles[i][1] for i in self._matching(query, filters))

    def search(self, query="", **filters):
        """Yield matching IDs, reading only relevant locator pages."""
        wanted = set(self._matching(query, filters))
        pages = {page for i in wanted for page in self._profiles[i][2]}
        for page in sorted(pages):
            keys, values = self._child(page)
            for key, value in zip(keys, values, strict=True):
                if _LOCATOR.unpack(value)[1] in wanted:
                    yield key.decode()

    def __getitem__(self, key):
        from .ggg import loads

        return loads(self.record(key))
