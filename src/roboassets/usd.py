"""Standalone OpenUSD stages with explicit SI units and rigid-body constraints."""

from math import degrees
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

from .exchange import links, mass_properties, primitive


def serialize(model, ext):
    from pxr import Gf, Usd, UsdGeom, UsdPhysics, UsdShade

    stage = Usd.Stage.CreateInMemory()
    UsdGeom.SetStageUpAxis(stage, UsdGeom.Tokens.z)
    UsdGeom.SetStageMetersPerUnit(stage, 1.0)
    UsdPhysics.SetStageKilogramsPerUnit(stage, 1.0)
    root = "/" + model.name
    stage.SetDefaultPrim(UsdGeom.Xform.Define(stage, root).GetPrim())
    materials = {}
    for key, j, parts in links(model):
        path = root + "/link_" + key
        link = UsdGeom.Xform.Define(stage, path).GetPrim()
        if key != "fixed":
            UsdPhysics.RigidBodyAPI.Apply(link)
            api = UsdPhysics.MassAPI.Apply(link)
            mass, center, inertia = mass_properties(model, parts)
            moments, axes = np.linalg.eigh(inertia)
            if np.linalg.det(axes) < 0:
                axes[:, 0] *= -1
            api.CreateMassAttr(float(mass))
            api.CreateCenterOfMassAttr(Gf.Vec3f(*center.tolist()))
            api.CreateDiagonalInertiaAttr(Gf.Vec3f(*moments.tolist()))
            rot = Gf.Matrix3d(*axes.T.ravel().tolist()).ExtractRotation().GetQuat()
            api.CreatePrincipalAxesAttr(Gf.Quatf(rot))
        for p in parts:
            for physical in (False, True):
                if physical and not (p.collision or p.name in model.attachments):
                    continue
                if not physical and not p.visible:
                    continue
                item = path + ("/contact_" if physical else "/visual_") + p.name
                kind, size, axis = primitive(p, physical)
                if kind == "box":
                    shape = UsdGeom.Cube.Define(stage, item)
                    shape.CreateSizeAttr(1.0)
                elif kind == "sphere":
                    shape = UsdGeom.Sphere.Define(stage, item)
                    shape.CreateRadiusAttr(size[0])
                else:
                    shape = UsdGeom.Cylinder.Define(stage, item)
                    shape.CreateAxisAttr(axis.upper())
                    shape.CreateRadiusAttr(size[0])
                    shape.CreateHeightAttr(size[1])
                shape.AddTranslateOp().Set(Gf.Vec3d(*p.center))
                if kind == "box":
                    shape.AddScaleOp().Set(Gf.Vec3f(*map(float, size)))
                if physical:
                    shape.CreateVisibilityAttr(UsdGeom.Tokens.invisible)
                    UsdPhysics.CollisionAPI.Apply(shape.GetPrim())
                    if p.friction not in materials:
                        mat = UsdShade.Material.Define(stage, root + f"/friction_{len(materials)}")
                        friction = UsdPhysics.MaterialAPI.Apply(mat.GetPrim())
                        friction.CreateStaticFrictionAttr(p.friction)
                        friction.CreateDynamicFrictionAttr(p.friction)
                        materials[p.friction] = mat
                    UsdShade.MaterialBindingAPI.Apply(shape.GetPrim()).Bind(
                        materials[p.friction], materialPurpose="physics"
                    )
                else:
                    color = (np.asarray(p.finish.rgb) / 255) ** 2.2
                    shape.CreateDisplayColorAttr([Gf.Vec3f(*color.tolist())])
        if j:
            schema = UsdPhysics.RevoluteJoint if j.pivot else UsdPhysics.PrismaticJoint
            joint = schema.Define(stage, root + "/joint_" + key)
            joint.CreateBody1Rel().SetTargets([link.GetPath()])
            joint.CreateAxisAttr("X")
            # Axis rotation is identical in both local frames at the rest pose.
            rot = Gf.Quatf(Gf.Rotation(Gf.Vec3d(1, 0, 0), Gf.Vec3d(*j.axis)).GetQuat())
            pivot = Gf.Vec3f(*(j.pivot or (0, 0, 0)))
            joint.CreateLocalPos0Attr(pivot)
            joint.CreateLocalPos1Attr(pivot)
            joint.CreateLocalRot0Attr(rot)
            joint.CreateLocalRot1Attr(rot)
            joint.CreateLowerLimitAttr(0.0)
            joint.CreateUpperLimitAttr(degrees(j.travel) if j.pivot else j.travel)
    if ext == ".usda":
        return stage.GetRootLayer().ExportToString().encode()
    with TemporaryDirectory() as tmp:
        file = Path(tmp) / ("asset" + ext)
        if not stage.GetRootLayer().Export(str(file)):
            raise ValueError("USD export failed")
        return file.read_bytes()
