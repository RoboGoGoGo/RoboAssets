"""Product displays. The footprint of each product determines its shelf spacing."""

from .everyday import Collection
from .model import Site


class Display(Collection):
    def product(self, name, grams, *parts, grip=0, target=None):
        sites = ()
        if target:
            action, index, offset = target
            part = parts[index]
            if not part.name:
                raise ValueError(f"Name the target on {name}")
            sites = (Site(part.name, part.name, (action,), offset),)
        self.add(name, grams, None, *parts, grip=grip, sites=sites)

    def arrange(self):
        """Lay out low products in front. Keep each support plane at z=0."""
        sizes = {}
        for name, design in self.items.items():
            sizes[name] = tuple(
                round(
                    1000
                    * (
                        max(p.center[i] + p.size[i] / 2 for p in design.members)
                        - min(p.center[i] - p.size[i] / 2 for p in design.members)
                    ),
                    5,
                )
                for i in range(3)
            )
        ordered = sorted(sizes, key=lambda k: sizes[k][2])
        gap = max(15, max(max(s) for s in sizes.values()) * 0.09)
        # Split by total width, preserving the height order.
        span = sum(w + gap for w, _, _ in sizes.values())
        rows = [[]]
        used = 0
        for name in ordered:
            width = sizes[name][0] + gap
            if len(rows) == 1 and used and used + width / 2 > span / 2:
                rows.append([])
            rows[-1].append(name)
            used += width
        depths = [max(sizes[n][1] for n in row) for row in rows]
        y = -(sum(depths) + (len(rows) - 1) * gap) / 2
        for row, depth in zip(rows, depths, strict=True):
            x = -(sum(sizes[n][0] for n in row) + gap * (len(row) - 1)) / 2
            for name in row:
                w = sizes[name][0]
                self.layout[name] = (x + w / 2, y + depth / 2, 0)
                x += w + gap
            y += depth + gap
        return self
