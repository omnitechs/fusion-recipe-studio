"""Builds an OmniTechs CAD recipe (version 1) inside Fusion.

Runs on Fusion's main thread only (called from a custom event handler).
Recipe units are millimetres and degrees; Fusion's internal unit is centimetres.
The coordinate conventions match the OpenSCAD compiler in
the OmniTechs parametric parts project so both lanes produce the same part.
"""

import math
import os

import adsk.core
import adsk.fusion

MM = 0.1  # mm -> cm


class RecipeError(Exception):
    pass


def resolve(value, params):
    if isinstance(value, (int, float)):
        return float(value)
    if isinstance(value, str) and value.startswith("$") and value[1:] in params:
        return float(params[value[1:]])
    raise RecipeError("unknown_parameter:%s" % value)


class Builder:
    def __init__(self, design, params):
        self.design = design
        self.root = design.rootComponent
        self.params = params or {}
        self.tbm = adsk.fusion.TemporaryBRepManager.get()
        self.warnings = []

    # ---- helpers -------------------------------------------------------
    def v(self, value):
        return resolve(value, self.params)

    def mm(self, value):
        return self.v(value) * MM

    def p3(self, x, y, z):
        return adsk.core.Point3D.create(x, y, z)

    def _copy_feature_bodies(self, feature, sketch=None):
        bodies = []
        for i in range(feature.bodies.count):
            bodies.append(self.tbm.copy(feature.bodies.item(i)))
        for i in range(feature.bodies.count - 1, -1, -1):
            try:
                feature.bodies.item(i).deleteMe()
            except Exception:  # noqa: BLE001 - body may already be gone with the feature
                pass
        try:
            feature.deleteMe()
        except Exception:  # noqa: BLE001
            pass
        if sketch is not None:
            try:
                sketch.deleteMe()
            except Exception:  # noqa: BLE001
                pass
        return bodies

    def _union_all(self, bodies):
        if not bodies:
            raise RecipeError("empty_result")
        target = bodies[0]
        for tool in bodies[1:]:
            if not self.tbm.booleanOperation(target, tool, adsk.fusion.BooleanTypes.UnionBooleanType):
                raise RecipeError("union_failed")
        return target

    def _transform(self, bodies, matrix):
        for body in bodies:
            if not self.tbm.transform(body, matrix):
                raise RecipeError("transform_failed")
        return bodies

    def _real(self, body):
        """Temporary body -> real body in the direct-modelling design (needed for fillet/shell)."""
        return self.root.bRepBodies.add(body)

    # ---- node evaluation ----------------------------------------------
    def build(self, node):
        """Returns a list of temporary BRep bodies."""
        op = node.get("op")
        handler = getattr(self, "op_" + str(op), None)
        if handler is None:
            raise RecipeError("unsupported_op:%s" % op)
        return handler(node)

    def op_box(self, node):
        x, y, z = (self.mm(s) for s in node["size"])
        cx, cy, cz = (0.0, 0.0, 0.0) if node.get("center") else (x / 2, y / 2, z / 2)
        box = adsk.core.OrientedBoundingBox3D.create(
            self.p3(cx, cy, cz), adsk.core.Vector3D.create(1, 0, 0), adsk.core.Vector3D.create(0, 1, 0), x, y, z
        )
        return [self.tbm.createBox(box)]

    def op_cylinder(self, node):
        r1 = self.mm(node["radius"])
        r2 = self.mm(node["radiusTop"]) if node.get("radiusTop") is not None else r1
        h = self.mm(node["height"])
        z0 = -h / 2 if node.get("center") else 0.0
        if r2 <= 0:
            r2 = 1e-4  # a true cone point is not a valid BRep end; keep a tiny tip
        return [self.tbm.createCylinderOrCone(self.p3(0, 0, z0), r1, self.p3(0, 0, z0 + h), r2)]

    def op_sphere(self, node):
        return [self.tbm.createSphere(self.p3(0, 0, 0), self.mm(node["radius"]))]

    def _polygon_sketch(self, plane, points):
        sketch = self.root.sketches.add(plane)
        lines = sketch.sketchCurves.sketchLines
        pts = [sketch.modelToSketchSpace(p) for p in points]
        for i, p in enumerate(pts):
            lines.addByTwoPoints(p, pts[(i + 1) % len(pts)])
        if sketch.profiles.count == 0:
            sketch.deleteMe()
            raise RecipeError("invalid_profile")
        return sketch

    def _largest_profile(self, sketch):
        best, area = None, -1.0
        for i in range(sketch.profiles.count):
            prof = sketch.profiles.item(i)
            a = prof.areaProperties().area
            if a > area:
                best, area = prof, a
        return best

    def op_extrude(self, node):
        points = [self.p3(self.mm(x), self.mm(y), 0) for x, y in node["profile"]]
        sketch = self._polygon_sketch(self.root.xYConstructionPlane, points)
        profile = self._largest_profile(sketch)
        feature = self.root.features.extrudeFeatures.addSimple(
            profile, adsk.core.ValueInput.createByReal(self.mm(node["height"])),
            adsk.fusion.FeatureOperations.NewBodyFeatureOperation,
        )
        return self._copy_feature_bodies(feature, sketch)

    def op_revolve(self, node):
        points = [self.p3(self.mm(r), 0, self.mm(z)) for r, z in node["profile"]]
        sketch = self._polygon_sketch(self.root.xZConstructionPlane, points)
        profile = self._largest_profile(sketch)
        axis = sketch.sketchCurves.sketchLines.addByTwoPoints(
            sketch.modelToSketchSpace(self.p3(0, 0, -1)), sketch.modelToSketchSpace(self.p3(0, 0, 1))
        )
        axis.isConstruction = True
        revolves = self.root.features.revolveFeatures
        inp = revolves.createInput(profile, axis, adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
        angle = self.v(node["angle"]) if node.get("angle") is not None else 360.0
        inp.setAngleExtent(False, adsk.core.ValueInput.createByReal(math.radians(angle)))
        feature = revolves.add(inp)
        return self._copy_feature_bodies(feature, sketch)

    def op_text(self, node):
        size = self.mm(node["size"])
        height = self.mm(node["height"])
        sketch = self.root.sketches.add(self.root.xYConstructionPlane)
        texts = sketch.sketchTexts
        inp = texts.createInput2(node["text"], size)
        width = max(size * len(node["text"]) * 1.2, size * 2)
        halign = node.get("halign", "center")
        h_enum = {
            "left": adsk.core.HorizontalAlignments.LeftHorizontalAlignment,
            "center": adsk.core.HorizontalAlignments.CenterHorizontalAlignment,
            "right": adsk.core.HorizontalAlignments.RightHorizontalAlignment,
        }[halign]
        x0 = {"left": 0.0, "center": -width / 2, "right": -width}[halign]
        inp.setAsMultiLine(
            self.p3(x0, -size, 0), self.p3(x0 + width, size, 0), h_enum,
            adsk.core.VerticalAlignments.MiddleVerticalAlignment, 0,
        )
        inp.fontName = "Times New Roman" if node.get("font") == "serif" else "Arial"
        text = texts.add(inp)
        feature = self.root.features.extrudeFeatures.addSimple(
            text, adsk.core.ValueInput.createByReal(height), adsk.fusion.FeatureOperations.NewBodyFeatureOperation
        )
        return self._copy_feature_bodies(feature, sketch)

    def op_mesh(self, node):
        raise RecipeError("mesh_requires_openscad")

    def op_union(self, node):
        bodies = []
        for child in node["children"]:
            bodies.extend(self.build(child))
        return [self._union_all(bodies)]

    def _bool(self, node, kind):
        first = self._union_all(self.build(node["children"][0]))
        for child in node["children"][1:]:
            for tool in self.build(child):
                if not self.tbm.booleanOperation(first, tool, kind):
                    raise RecipeError("boolean_failed")
        return [first]

    def op_difference(self, node):
        return self._bool(node, adsk.fusion.BooleanTypes.DifferenceBooleanType)

    def op_intersection(self, node):
        return self._bool(node, adsk.fusion.BooleanTypes.IntersectionBooleanType)

    def op_translate(self, node):
        x, y, z = (self.mm(o) for o in node["offset"])
        m = adsk.core.Matrix3D.create()
        m.translation = adsk.core.Vector3D.create(x, y, z)
        return self._transform(self.build(node["child"]), m)

    def _rotation(self, ax, ay, az):
        origin = self.p3(0, 0, 0)
        m = adsk.core.Matrix3D.create()
        for angle, axis in ((ax, (1, 0, 0)), (ay, (0, 1, 0)), (az, (0, 0, 1))):
            if angle:
                r = adsk.core.Matrix3D.create()
                r.setToRotation(math.radians(angle), adsk.core.Vector3D.create(*axis), origin)
                m.transformBy(r)  # OpenSCAD order: X, then Y, then Z
        return m

    def op_rotate(self, node):
        ax, ay, az = (self.v(a) for a in node["angles"])
        return self._transform(self.build(node["child"]), self._rotation(ax, ay, az))

    def op_scale(self, node):
        sx, sy, sz = (self.v(f) for f in node["factors"])
        m = adsk.core.Matrix3D.create()
        m.setCell(0, 0, sx)
        m.setCell(1, 1, sy)
        m.setCell(2, 2, sz)
        try:
            return self._transform(self.build(node["child"]), m)
        except RecipeError:
            raise RecipeError("non_uniform_scale_unsupported")

    def op_mirror(self, node):
        nx, ny, nz = (self.v(n) for n in node["normal"])
        length = math.sqrt(nx * nx + ny * ny + nz * nz)
        nx, ny, nz = nx / length, ny / length, nz / length
        n = (nx, ny, nz)
        m = adsk.core.Matrix3D.create()
        for i in range(3):
            for j in range(3):
                m.setCell(i, j, (1.0 if i == j else 0.0) - 2 * n[i] * n[j])
        try:
            return self._transform(self.build(node["child"]), m)
        except RecipeError:
            raise RecipeError("mirror_failed")

    def op_linear_pattern(self, node):
        count = int(self.v(node["count"]))
        dx, dy, dz = (self.mm(s) for s in node["spacing"])
        result = []
        for k in range(count):
            m = adsk.core.Matrix3D.create()
            m.translation = adsk.core.Vector3D.create(dx * k, dy * k, dz * k)
            result.extend(self._transform(self.build(node["child"]), m))
        return [self._union_all(result)]

    def op_circular_pattern(self, node):
        count = int(self.v(node["count"]))
        angle = self.v(node["angle"]) if node.get("angle") is not None else 360.0
        step = angle / count if angle >= 360 else (angle / (count - 1) if count > 1 else 0.0)
        result = []
        for k in range(count):
            result.extend(self._transform(self.build(node["child"]), self._rotation(0, 0, step * k)))
        return [self._union_all(result)]

    def op_fillet(self, node):
        radius = self.mm(node["radius"])
        out = []
        for temp in self.build(node["child"]):
            body = self._real(temp)
            edges = adsk.core.ObjectCollection.create()
            for i in range(body.edges.count):
                edges.add(body.edges.item(i))
            fillets = self.root.features.filletFeatures
            inp = fillets.createInput()
            value = adsk.core.ValueInput.createByReal(radius)
            try:
                inp.edgeSetInputs.addConstantRadiusEdgeSet(edges, value, True)
            except AttributeError:
                inp.addConstantRadiusEdgeSet(edges, value, True)
            try:
                feature = fillets.add(inp)
            except Exception:  # noqa: BLE001 - radius too large for some edge
                self.warnings.append("fillet_skipped_radius_too_large")
                out.append(self.tbm.copy(body))
                body.deleteMe()
                continue
            out.append(self.tbm.copy(body))
            body.deleteMe()
            try:
                feature.deleteMe()
            except Exception:  # noqa: BLE001
                pass
        return out

    def op_shell(self, node):
        thickness = self.mm(node["thickness"])
        out = []
        for temp in self.build(node["child"]):
            body = self._real(temp)
            entities = adsk.core.ObjectCollection.create()
            if node.get("openTop"):
                top, top_z = None, -1e9
                for i in range(body.faces.count):
                    face = body.faces.item(i)
                    if face.geometry.surfaceType != adsk.core.SurfaceTypes.PlaneSurfaceType:
                        continue
                    _, normal = face.evaluator.getNormalAtPoint(face.pointOnFace)
                    z = face.centroid.z
                    if normal.z > 0.99 and z > top_z:
                        top, top_z = face, z
                if top is None:
                    raise RecipeError("open_top_face_not_found")
                entities.add(top)
            else:
                entities.add(body)
            shells = self.root.features.shellFeatures
            inp = shells.createInput(entities, False)
            inp.insideThickness = adsk.core.ValueInput.createByReal(thickness)
            shells.add(inp)
            out.append(self.tbm.copy(body))
            body.deleteMe()
        return out


def execute(app, recipe, out_dir, mesh_refinement="high", keep_document=False):
    """Creates a new document, builds the recipe, exports files. Returns (files, report)."""
    if recipe.get("version") != 1:
        raise RecipeError("unsupported_recipe_version")
    doc = app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
    design = adsk.fusion.Design.cast(app.activeProduct)
    design.designType = adsk.fusion.DesignTypes.DirectDesignType
    builder = Builder(design, recipe.get("parameters", {}))
    try:
        bodies = builder.build(recipe["root"])
        real = [design.rootComponent.bRepBodies.add(b) for b in bodies]
        for i, body in enumerate(real):
            body.name = "%s %d" % (recipe.get("title", "Part")[:40], i + 1)
        root = design.rootComponent
        exporter = design.exportManager
        files = {}
        formats = set(recipe.get("formats", ["stl", "step"])) | {"stl"}
        if "stl" in formats:
            path = os.path.join(out_dir, "model.stl")
            opt = exporter.createSTLExportOptions(root, path)
            opt.isBinaryFormat = True
            opt.meshRefinement = {
                "low": adsk.fusion.MeshRefinementSettings.MeshRefinementLow,
                "medium": adsk.fusion.MeshRefinementSettings.MeshRefinementMedium,
            }.get(mesh_refinement, adsk.fusion.MeshRefinementSettings.MeshRefinementHigh)
            exporter.execute(opt)
            files["stl"] = path
        if "step" in formats:
            path = os.path.join(out_dir, "model.step")
            exporter.execute(exporter.createSTEPExportOptions(path, root))
            files["step"] = path
        if "3mf" in formats:
            path = os.path.join(out_dir, "model.3mf")
            try:
                exporter.execute(exporter.createC3MFExportOptions(root, path))
                files["3mf"] = path
            except Exception:  # noqa: BLE001 - older Fusion builds
                builder.warnings.append("3mf_export_unavailable")
        if "f3d" in formats:
            path = os.path.join(out_dir, "model.f3d")
            exporter.execute(exporter.createFusionArchiveExportOptions(path, root))
            files["f3d"] = path
        box = root.boundingBox
        volume = 0.0
        for body in real:
            try:
                volume += body.volume
            except Exception:  # noqa: BLE001
                pass
        report = {
            "boundingBoxMm": [
                round((box.maxPoint.x - box.minPoint.x) * 10, 2),
                round((box.maxPoint.y - box.minPoint.y) * 10, 2),
                round((box.maxPoint.z - box.minPoint.z) * 10, 2),
            ],
            "volumeCm3": round(volume, 3),
            "bodies": len(real),
            "watertight": all(body.isSolid for body in real),
            "warnings": builder.warnings[:20],
            "executor": "fusion",
        }
        return files, report
    finally:
        if not keep_document:
            try:
                doc.close(False)
            except Exception:  # noqa: BLE001
                pass
