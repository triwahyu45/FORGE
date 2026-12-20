#!/usr/bin/env python3
"""Inspect STL or OBJ triangle geometry in the units stored in the file."""

import argparse
from collections import Counter
import json
import math
from pathlib import Path
import struct
import sys

Point = tuple[float, float, float]
Triangle = tuple[Point, Point, Point]
STL_RECORD = struct.Struct("<12fH")


def point(values) -> Point:
    x, y, z = map(float, values)
    if not all(map(math.isfinite, (x, y, z))):
        raise ValueError("non-finite vertex")
    return x, y, z


def read_stl(data: bytes):
    if len(data) >= 84:
        count = struct.unpack_from("<I", data, 80)[0]
        if len(data) == 84 + count * STL_RECORD.size:
            for row in STL_RECORD.iter_unpack(memoryview(data)[84:]):
                yield point(row[3:6]), point(row[6:9]), point(row[9:12])
            return
    lines = data.decode("utf-8-sig").splitlines()
    if not lines or not lines[0].strip().lower().startswith("solid"):
        raise ValueError("invalid STL header or binary record count")
    vertices = None
    closed = False
    for line in lines:
        fields = line.lower().split()
        if not fields:
            continue
        keyword = fields[0]
        if keyword == "facet" and vertices is None:
            vertices = []
        elif keyword == "vertex" and vertices is not None:
            vertices.append(point(fields[1:]))
        elif keyword == "endfacet" and vertices is not None and len(vertices) == 3:
            yield tuple(vertices)
            vertices = None
        elif keyword == "endsolid" and vertices is None:
            closed = True
        elif keyword not in ("solid", "outer", "endloop"):
            raise ValueError("invalid ASCII STL facet")
    if vertices is not None or not closed:
        raise ValueError("incomplete ASCII STL")


def read_obj(lines):
    vertices = []
    for line in lines:
        fields = line.partition("#")[0].split()
        if not fields:
            continue
        if fields[0] == "v":
            vertices.append(point(fields[1:4]))
        elif fields[0] == "f":
            face = []
            for field in fields[1:]:
                index = int(field.split("/", 1)[0])
                offset = index - 1 if index > 0 else len(vertices) + index
                if index == 0 or not 0 <= offset < len(vertices):
                    raise ValueError("OBJ vertex index out of range")
                face.append(vertices[offset])
            if len(face) < 3:
                raise ValueError("OBJ face requires at least three vertices")
            for index in range(1, len(face) - 1):
                yield face[0], face[index], face[index + 1]


def subtract(a: Point, b: Point) -> Point:
    return tuple(x - y for x, y in zip(a, b))


def cross(a: Point, b: Point) -> Point:
    x, y, z = a
    u, v, w = b
    return y * w - z * v, z * u - x * w, x * v - y * u


def inspect_mesh(triangles, ground_tol: float) -> dict:
    lower = [math.inf] * 3
    upper = [-math.inf] * 3
    count = degenerate = 0
    edges = Counter()
    directions = Counter()
    volumes = []
    origin = None
    for a, b, c in triangles:
        count += 1
        for vertex in (a, b, c):
            for axis, value in enumerate(vertex):
                lower[axis] = min(lower[axis], value)
                upper[axis] = max(upper[axis], value)
        if not any(cross(subtract(b, a), subtract(c, a))):
            degenerate += 1
            continue
        if origin is None:
            origin = a
        for left, right in ((a, b), (b, c), (c, a)):
            edge = tuple(sorted((left, right)))
            edges[edge] += 1
            directions[edge] += 1 if left < right else -1
        normal = cross(subtract(b, origin), subtract(c, origin))
        volumes.append(sum(x * y for x, y in zip(subtract(a, origin), normal)) / 6)
    boundary = sum(n == 1 for n in edges.values())
    non_manifold = sum(n > 2 for n in edges.values())
    winding_conflicts = sum(n == 2 and directions[edge] != 0 for edge, n in edges.items())
    watertight = bool(edges) and not (boundary or non_manifold)
    bounds = {"min": lower, "max": upper, "size": subtract(upper, lower)} if count else None
    if bounds and not all(map(math.isfinite, bounds["size"])):
        raise ValueError("bounding box exceeds numeric range")
    volume = math.fsum(volumes) if watertight and not winding_conflicts else None
    if volume is not None and not math.isfinite(volume):
        raise ValueError("volume exceeds numeric range")
    return {
        "triangle_count": count,
        "degenerate_count": degenerate,
        "bounding_box": bounds,
        "min_z": lower[2] if count else None,
        "grounded": bool(count) and abs(lower[2]) <= ground_tol,
        "boundary_edges": boundary,
        "non_manifold_edges": non_manifold,
        "winding_conflicts": winding_conflicts,
        "watertight": watertight,
        "signed_volume": volume,
    }


def audit(path: Path, ground_tol: float) -> dict:
    suffix = path.suffix.lower()
    if suffix == ".stl":
        return inspect_mesh(read_stl(path.read_bytes()), ground_tol)
    if suffix == ".obj":
        with path.open(encoding="utf-8-sig") as source:
            return inspect_mesh(read_obj(source), ground_tol)
    raise ValueError("expected an STL or OBJ file")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paths", nargs="+", type=Path)
    parser.add_argument("--max-deg", type=int, default=0)
    parser.add_argument("--ground-tol", type=float, default=1e-6)
    parser.add_argument("--strict", action="store_true")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    if args.max_deg < 0 or not math.isfinite(args.ground_tol) or args.ground_tol < 0:
        parser.error("thresholds must be finite and nonnegative")
    results = []
    failed = False
    for path in args.paths:
        try:
            result = audit(path, args.ground_tol)
        except (OSError, ValueError, OverflowError) as error:
            result = {"error": str(error)}
            failed = True
        else:
            result["passed"] = bool(result["triangle_count"] and result["grounded"]
                                    and result["degenerate_count"] <= args.max_deg)
            failed |= args.strict and not result["passed"]
        results.append({"path": str(path), **result})
    if args.json:
        print(json.dumps(results[0] if len(results) == 1 else results, allow_nan=False))
    else:
        for result in results:
            print(result["path"])
            print("\n".join(f"  {key}: {value}" for key, value in result.items() if key != "path"))
    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
