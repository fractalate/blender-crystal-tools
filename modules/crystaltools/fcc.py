import bpy
import bmesh
import math


def make_atom(radius, location, cut_normals=None):
    # start with a sphere
    bpy.ops.mesh.primitive_uv_sphere_add(
        radius=radius,
        location=location,
    )
    sphere = bpy.context.active_object

    # copy out the sphere's mesh (we'll manipulate it and put it back)
    bm = bmesh.new()
    bm.from_mesh(sphere.data)

    # we want the rounded outside to be smooth
    for face in bm.faces:
        face.smooth = True

    if cut_normals:
        for normal in cut_normals:
            # bisect the sphere and keep only the stuff facing in the direction of the normal
            bmesh.ops.bisect_plane(
                bm,
                geom=[*bm.verts, *bm.edges, *bm.faces],
                dist=1e-6,
                plane_co=(0.0, 0.0, 0.0),
                plane_no=normal,
                clear_inner=True,
            )

            # find the rim of the hole we've created by doing the cut and fill it
            rim = [edge for edge in bm.edges if edge.is_boundary]
            cap = bmesh.ops.holes_fill(bm, edges=rim)

            # don't smooth across the flat cap we've created
            for face in cap["faces"]:
                face.smooth = False

    # and here's where we put the mesh back
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(sphere.data)
    bm.free()
    sphere.data.update()


# TODO I kindof want to draw all the atoms as spheres, then cut along the 6 faces of the cubes instead of cutting each
# sphere individually. that'll give me some ability to consider planes in crystal lattices.
# TODO I want to be able to make any kind of unit cell
def make_fcc_unit_cell():
    radius = 1.0
    full = 4 * radius / math.sqrt(2.0)
    half = full / 2

    make_atom(
        radius=radius,
        location=(0.0, 0.0, 0.0),
        cut_normals=[(1, 0, 0), (0, 1, 0), (0, 0, 1)],
    )
    make_atom(
        radius=radius,
        location=(full, 0.0, 0.0),
        cut_normals=[(-1, 0, 0), (0, 1, 0), (0, 0, 1)],
    )
    make_atom(
        radius=radius,
        location=(0.0, full, 0.0),
        cut_normals=[(1, 0, 0), (0, -1, 0), (0, 0, 1)],
    )
    make_atom(
        radius=radius,
        location=(full, full, 0.0),
        cut_normals=[(-1, 0, 0), (0, -1, 0), (0, 0, 1)],
    )
    make_atom(
        radius=radius,
        location=(0.0, 0.0, full),
        cut_normals=[(1, 0, 0), (0, 1, 0), (0, 0, -1)],
    )
    make_atom(
        radius=radius,
        location=(full, 0.0, full),
        cut_normals=[(-1, 0, 0), (0, 1, 0), (0, 0, -1)],
    )
    make_atom(
        radius=radius,
        location=(0.0, full, full),
        cut_normals=[(1, 0, 0), (0, -1, 0), (0, 0, -1)],
    )
    make_atom(
        radius=radius,
        location=(full, full, full),
        cut_normals=[(-1, 0, 0), (0, -1, 0), (0, 0, -1)],
    )

    make_atom(
        radius=radius,
        location=(half, 0.0, half),
        cut_normals=[(0, 1, 0)],
    )
    make_atom(
        radius=radius,
        location=(half, full, half),
        cut_normals=[(0, -1, 0)],
    )
    make_atom(
        radius=radius,
        location=(0.0, half, half),
        cut_normals=[(1, 0, 0)],
    )
    make_atom(
        radius=radius,
        location=(full, half, half),
        cut_normals=[(-1, 0, 0)],
    )
    make_atom(
        radius=radius,
        location=(half, half, 0.0),
        cut_normals=[(0, 0, 1)],
    )
    make_atom(
        radius=radius,
        location=(half, half, full),
        cut_normals=[(0, 0, -1)],
    )
