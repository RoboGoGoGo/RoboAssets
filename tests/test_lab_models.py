import hashlib
import json
import shutil
import subprocess
import unittest

import numpy as np

from roboassets import lab_models


class LaboratoryModels(unittest.TestCase):
    def test_assemblies_and_sensor_meshes(self):
        self.assertEqual(len(set(lab_models.names())), 140)
        worlds = rigid = live = 0
        for name in lab_models.names():
            row = lab_models.load(name)
            if "model" in row:
                self.assertIn(row["model"]["type"], ["assembly", "station"])
                worlds += 1
                continue
            parts = row["parts"]
            self.assertEqual(len(parts), len({p["name"] for p in parts}))
            for part in parts:
                self.assertRegex(part["color"], r"^#[0-9a-fA-F]{6}$")
                if "surface" in part:
                    self.assertIn(part["surface"], {"dynamic", "particles"})
                    live += 1
                else:
                    xyz = np.asarray(part["xyz"])
                    faces = np.asarray(part["faces"])
                    self.assertEqual(xyz.shape[1], 3)
                    self.assertEqual(faces.shape[1], 3)
                    self.assertTrue(np.isfinite(xyz).all())
                    self.assertTrue(faces.min() >= 0 and faces.max() < len(xyz))
                    rigid += 1
        self.assertEqual((worlds, rigid, live), (33, 1085, 117))
        meshes = json.loads(lab_models.resources()["instruments.json"])["meshes"]
        for key, mesh in meshes.items():
            raw = json.dumps(mesh, separators=(",", ":")).encode()
            self.assertEqual(key, hashlib.sha256(raw).hexdigest()[:16])

    def test_catalog_robots(self):
        from roboassets.robot_labs import ROBOTS, build, push_equipment

        catalog = json.loads(lab_models.resources()["instruments.json"])
        for key in ROBOTS:
            meshes = {}
            expected = build(key, meshes)
            self.assertEqual(catalog["models"][key], expected)
            for digest, mesh in meshes.items():
                self.assertEqual(catalog["meshes"][digest], mesh)
        self.assertEqual(lab_models.load("team_push")["equipment"], push_equipment())

    def test_independent_models(self):
        lab_models.load("team_lift")["model"].clear()
        self.assertIn("team", lab_models.load("team_lift")["model"])
        lab_models.load("pinch")["parts"][0]["xyz"].clear()
        self.assertTrue(lab_models.load("pinch")["parts"][0]["xyz"])

    @unittest.skipUnless(shutil.which("node"), "Run with Node to check procedural geometry")
    def test_visual_catalog(self):
        js = lab_models.resources()["viewer_data/models.js"]
        check = b"""
        console.log(JSON.stringify(Object.fromEntries(
          Object.keys(instruments).map(n => [n, housing(n).length]))))
        """
        result = json.loads(subprocess.check_output(["node", "-"], input=js + check))
        self.assertEqual(set(result), set(lab_models.names()))
        for name, count in result.items():
            self.assertEqual(count > 0, "model" in lab_models.load(name), name)

    @unittest.skipUnless(shutil.which("node"), "Run with Node to check procedural geometry")
    def test_link_fittings(self):
        rigs = {}
        for scene in lab_models.names():
            if scene in {"servo", "team_push", "panda_reach", "scara_transfer"}:
                continue  # Dedicated servo geometry and catalog robot meshes.
            rig = lab_models.load(scene)
            if "model" in rig:
                rigs[scene] = None
                continue
            rigs[scene] = {
                part["name"]: (np.ptp(part["xyz"], axis=0) * 500).tolist()
                for part in rig["parts"] if "xyz" in part
            }
        check = """
        const assert = require("node:assert/strict");
        for (const [scene, dimensions] of Object.entries(rigs)) {
          const parts = [];
          if (dimensions === null) fitWorld(scene, parts);
          else for (const [name, half] of Object.entries(dimensions)) {
            fitInstrument(scene, name, half, parts);
          }
          assert.ok(parts.length > 0, scene);
          for (const p of parts) {
            if (p.hose) {
              const vertices = sweepHose(p.hose, p.radius);
              assert.ok(vertices.length && vertices.every(Number.isFinite), scene);
            } else {
              assert.ok(p.position.every(Number.isFinite), scene);
              assert.ok(p.size.every(v => v > 0 && Number.isFinite(v)), scene);
            }
          }
        }
        """
        source = lab_models.resources()["viewer_data/models.js"].decode()
        subprocess.run(["node", "-"], input=source + "\nconst rigs = " + json.dumps(rigs) + ";\n" + check,
                       text=True, check=True)
