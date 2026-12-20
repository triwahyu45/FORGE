"""Offline unit tests."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import contextlib
import io
import json
import struct
import tempfile
import unittest

import cad_qa

VERTICES = [(0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0),
            (0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)]
FACES = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4),
         (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
TRIANGLES = [tuple(VERTICES[i] for i in (a, b, c)) for a, x, y, z in FACES
             for b, c in ((x, y), (y, z))]


def ascii_stl(triangles):
    facets = [
        "facet normal 0 0 0\nouter loop\n" +
        "\n".join("vertex %s %s %s" % v for v in tri) + "\nendloop\nendfacet"
        for tri in triangles
    ]
    return "solid cube\n" + "\n".join(facets) + "\nendsolid cube\n"


class CADTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)

    def cube(self, path):
        result = cad_qa.audit(path, 1e-6)
        self.assertEqual(result["triangle_count"], 12)
        self.assertEqual(result["degenerate_count"], 0)
        self.assertEqual(result["boundary_edges"], 0)
        self.assertEqual(result["non_manifold_edges"], 0)
        self.assertTrue(result["watertight"])
        self.assertTrue(result["grounded"])
        self.assertAlmostEqual(result["signed_volume"], 1.0)
        return result

    def test_ascii_stl(self):
        path = self.root / "unit.stl"
        path.write_text(ascii_stl(TRIANGLES), encoding="utf-8")
        self.cube(path)

    def test_binary_stl_with_solid_header(self):
        path = self.root / "unit.stl"
        header = b"solid cube".ljust(80, b"\0") + struct.pack("<I", len(TRIANGLES))
        path.write_bytes(header + b"".join(
            struct.pack("<12fH", 0, 0, 0, *a, *b, *c, 0) for a, b, c in TRIANGLES
        ))
        self.cube(path)

    def test_obj_quads_and_negative_indices(self):
        path = self.root / "unit.obj"
        path.write_text(
            "\n".join("v %s %s %s" % p for p in VERTICES) + "\n" +
            "\n".join("f " + " ".join(str(i - len(VERTICES)) for i in face) for face in FACES),
            encoding="utf-8"
        )
        self.cube(path)

    def test_degenerate_and_boundary(self):
        result = cad_qa.inspect_mesh([TRIANGLES[0], ((0, 0, 0), (1, 0, 0), (2, 0, 0))], 1e-6)
        self.assertEqual(result["degenerate_count"], 1)
        self.assertEqual(result["boundary_edges"], 3)
        self.assertFalse(result["watertight"])
        self.assertIsNone(result["signed_volume"])

    def test_non_manifold_edge(self):
        result = cad_qa.inspect_mesh([TRIANGLES[0]] * 3, 1e-6)
        self.assertEqual(result["non_manifold_edges"], 3)
        self.assertFalse(result["watertight"])

    def test_ungrounded_strict_and_json_schema(self):
        path = self.root / "floating.stl"
        moved = [tuple((x, y, z + 0.25) for x, y, z in tri) for tri in TRIANGLES]
        path.write_text(ascii_stl(moved), encoding="utf-8")
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            self.assertEqual(cad_qa.main([str(path), "--strict", "--json"]), 1)
        report = json.loads(output.getvalue())
        self.assertEqual(report["min_z"], 0.25)
        self.assertEqual(report["bounding_box"], {
            "min": [0, 0, 0.25], "max": [1, 1, 1.25], "size": [1, 1, 1],
        })
        self.assertFalse(report["passed"])
        self.assertAlmostEqual(report["signed_volume"], 1.0)

    def test_empty_mesh(self):
        result = cad_qa.inspect_mesh([], 1e-6)
        self.assertEqual(result["triangle_count"], 0)
        self.assertFalse(result["watertight"])
        self.assertFalse(result["grounded"])
