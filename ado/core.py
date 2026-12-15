"""Deterministic research planning on explicit, trusted local input."""
from math import isfinite


def require(condition, message):
    if not condition:
        raise ValueError(message)


def fields(obj, names):
    require(isinstance(obj, dict) and set(obj) == set(names.split()),
            "invalid object fields")


def identifier(value):
    require(isinstance(value, str) and bool(value.strip()), "invalid ID")
    return value


def number(value, *, nullable=False):
    if nullable and value is None:
        return None
    require(type(value) in (int, float), "expected number")
    try:
        finite = isfinite(value)
    except OverflowError:
        finite = False
    require(finite, "non-finite number")
    return value


def integer(value, minimum=0):
    require(type(value) is int and minimum <= value <= 10**12,
            "invalid integer budget or cost")
    return value


def direction(value):
    require(value in ("min", "max"), "invalid direction")
    return value


def rows(value):
    require(isinstance(value, list), "expected list")
    return value


def unique(values):
    seen = set()
    for value in values:
        require(value not in seen, "duplicate ID or pair")
        seen.add(value)
    return seen


def dominates(left, right, objectives):
    """All objectives must be present and measured under one manifest."""
    comparisons = [
        (left[k] <= right[k], left[k] < right[k]) if d == "min"
        else (left[k] >= right[k], left[k] > right[k])
        for k, d in objectives.items()
    ]
    return all(a for a, _ in comparisons) and any(b for _, b in comparisons)


def plan(data):
    fields(data, "schema_version architecture manifest budget domains gaps coverage candidates objectives measurements")
    require(type(data["schema_version"]) is int and data["schema_version"] == 1,
            "unsupported schema")
    architecture = identifier(data["architecture"])
    manifest = identifier(data["manifest"])
    budget = integer(data["budget"])
    domains = unique(identifier(x) for x in rows(data["domains"]))
    gaps = {}
    for g in rows(data["gaps"]):
        fields(g, "id direction target current")
        key = identifier(g["id"])
        require(key not in gaps, "duplicate gap")
        target = number(g["target"])
        current = number(g["current"], nullable=True)
        d = direction(g["direction"])
        delta = None if current is None else max(0, target-current if d == "max" else current-target)
        number(delta, nullable=True)
        gaps[key] = delta

    coverage = {}
    for c in rows(data["coverage"]):
        fields(c, "gap domain searched")
        key = (identifier(c["gap"]), identifier(c["domain"]))
        require(key[0] in gaps and key[1] in domains, "unknown coverage reference")
        require(key not in coverage and type(c["searched"]) is bool,
                "invalid or duplicate coverage")
        coverage[key] = c["searched"]

    candidates = []
    excluded = []
    ids = set()
    for c in rows(data["candidates"]):
        fields(c, "id architecture gap domain approved cost gain information novelty risk")
        key = identifier(c["id"])
        require(key not in ids, "duplicate candidate")
        ids.add(key)
        require(identifier(c["gap"]) in gaps and identifier(c["domain"]) in domains,
                "unknown candidate reference")
        version = identifier(c["architecture"])
        require(type(c["approved"]) is bool, "invalid approved flag")
        cost = integer(c["cost"], 1)
        scores = [number(c[k]) for k in ("gain", "information", "novelty", "risk")]
        require(all(0 <= x <= 1 for x in scores), "proxy outside [0,1]")
        reason = ("UNAPPROVED" if not c["approved"] else
                  "STALE_ARCHITECTURE" if version != architecture else
                  "OVER_BUDGET" if cost > budget else None)
        if reason:
            excluded.append({"id": key, "reason": reason})
            continue
        gain, info, novelty, risk = scores
        score = (gain + .3*info + .2*novelty - .5*risk) / cost
        if score <= 0:
            excluded.append({"id": key, "reason": "NONPOSITIVE_PROXY"})
            continue
        candidates.append({"id": key, "score": score, "cost": cost})

    candidates.sort(key=lambda c: (-c["score"], c["id"]))
    objectives = {}
    for o in rows(data["objectives"]):
        fields(o, "id direction")
        key = identifier(o["id"])
        require(key not in objectives, "duplicate objective")
        objectives[key] = direction(o["direction"])
    require(bool(objectives), "no objectives")

    comparable = {}
    incomparable = []
    ids = set()
    for m in rows(data["measurements"]):
        fields(m, "id manifest values")
        key = identifier(m["id"])
        require(key not in ids, "duplicate measurement")
        ids.add(key)
        version = identifier(m["manifest"])
        values = m["values"]
        require(isinstance(values, dict) and set(values) == set(objectives),
                "measurement objectives mismatch")
        vals = {k: number(v, nullable=True) for k, v in values.items()}
        if version != manifest or any(v is None for v in vals.values()):
            incomparable.append(key)
        else:
            comparable[key] = vals
    frontier = sorted(k for k, v in comparable.items()
                      if not any(dominates(w, v, objectives)
                                 for j, w in comparable.items() if j != k))
    return {
        "schema_version": 1,
        "architecture": architecture,
        "manifest": manifest,
        "budget": budget,
        "gaps": gaps,
        "unexplored": [{"gap": g, "domain": d}
                       for g in sorted(gaps) for d in sorted(domains)
                       if not coverage.get((g, d), False)],
        "ranked_candidates": candidates,
        "excluded_candidates": sorted(excluded, key=lambda x: x["id"]),
        "next_candidate": candidates[0]["id"] if candidates else None,
        "reported_pareto": frontier,
        "incomparable_measurements": sorted(incomparable),
        "authority": "PROPOSAL_ONLY",
    }
