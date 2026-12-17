"""Catalog facets describe capabilities of the requested model at its actual fidelity."""

import json
import re
from functools import lru_cache

from .kits import data
from .library import _INDEX
from .powered import POWERED

_FIELDS = {
    "name",
    "role",
    "family",
    "environment",
    "interaction",
    "material",
    "motion",
    "mechanism",
    "behavior",
    "component",
    "fidelity",
    "tag",
    "effect",
    "state",
    "cluster",
}


@lru_cache(maxsize=1)
def _terms():
    return data("semantics")


def words(text):
    return set(re.findall(r"[a-z0-9]+", text.casefold()))


def _profile(model, name, tags):
    entry = _INDEX.get(model.name)
    family = entry.family if entry else "custom"
    obj = _terms()["objects"].get(model.name, {})
    role = obj.get("role")
    actions = set(model.affordances())
    if entry and (
        model.behavior or (not entry.behavior and family not in {"soft_food", "clothing"})
    ):
        actions.update(entry.interactions)
    effect = _terms()["behaviors"].get(model.behavior)
    if model.behavior == "powered":
        spec = POWERED[model.name]
        effect = "airflow" if "fan" in spec else _terms()["powered"][spec["kind"]]
    meaning = _terms()["effects"].get(effect, {})
    motion = "free" if model.movable else ("articulated" if model.joints else "fixed")
    group = (role or effect or model.behavior) if model.behavior else family
    facets = {
        "name": name,
        "family": family,
        "motion": motion,
        "cluster": f"{model.fidelity.lower()}/{motion}/{group}",
        "environment": obj.get("environment", entry.environment if entry else None),
        "role": role,
        "fidelity": model.fidelity,
        "behavior": model.behavior,
        "interaction": sorted(actions),
        "tag": list(tags),
        "mechanism": sorted({"slide" if j.pivot is None else "hinge" for j in model.joints}),
        "component": list(entry.components) if entry else [],
        "material": sorted(
            {p.material.name for p in model.parts if p.material}
            | (set(entry.materials) if entry else set())
        ),
        "effect": effect,
        "state": meaning.get("states", {}),
    }
    terms = [meaning.get("words", ""), _terms()["families"].get(family, "")]
    if model.behavior:
        terms.append(_terms()["roles"].get(role, ""))
    for value in facets.values():
        if isinstance(value, str):
            terms.append(value)
        elif value:
            terms.extend(value)
    facets["terms"] = sorted(words(" ".join(terms)))
    return json.dumps(facets, sort_keys=True), facets


@lru_cache(maxsize=8192)
def _template(kind, name, options, tags):
    from .ggg import _generate

    return _profile(_generate(kind, name, dict(options)), name, tags)


def describe_body(body):
    from .ggg import _check, _resolve, _unpack

    doc = _unpack(body)
    tags = tuple(doc.get("tags", ()))
    if "inline" in doc:
        model = _resolve(doc)
        return _profile(model, model.name, tags)
    kind = "reference" if "reference" in doc else "design"
    _check(kind, doc[kind], doc.get("params", {}))
    # Surface color, text, size and finish do not change the interaction taxonomy.
    options = tuple(
        (k, doc["params"][k]) for k in ("fidelity", "drawers") if k in doc.get("params", {})
    )
    try:
        return _template(kind, doc[kind], options, tags)
    except KeyError as exc:
        raise ValueError(f"Unknown GGG {kind} {doc[kind]!r}") from exc


def matching(profiles, query, filters):
    if filters.keys() - _FIELDS or not all(isinstance(v, str) for v in filters.values()):
        raise ValueError("Expected GGG semantic fields with string values")
    tokens = words(query)
    for i, (profile, _, _) in enumerate(profiles):
        if not tokens.issubset(profile["terms"]):
            continue
        for key, term in filters.items():
            value = profile[key]
            if isinstance(value, (list, dict)):
                if term not in value:
                    break
            elif value != term:
                break
        else:
            yield i
