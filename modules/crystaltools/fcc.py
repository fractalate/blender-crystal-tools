import bpy
import bmesh
import math
from math import pi, tan, atan, sin, asin, cos, acos, exp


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
# TODO I want to be able to make any kind of unit cell, even skewed ones or stretched ones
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

# TODO adjust this so I can go from miller indices to a plane
def draw_plane(miller_indices):
    # (110)
    bpy.ops.mesh.primitive_plane_add(size=2*4/2**.5, location=(4/2**.5/2,4/2**.5/2,4/2**.5/2), rotation=(pi/2,0,-pi/4))

    # (111)
    #lattice_parameter = 4/2**.5
    #x = lattice_parameter / 2
    #bpy.ops.mesh.primitive_plane_add(size=5*4/2**.5, location=(x, x, 0), rotation=(-atan(2/2**.5),0,-pi/4))

    plane = bpy.context.object
 
    mat = bpy.data.materials.new(name="Transparent Blue")
    mat.use_nodes = True
    
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.03, 0.2, 1.0, 1.0)
    bsdf.inputs["Alpha"].default_value = 0.3
    
    if hasattr(mat, "surface_render_method"):
        mat.surface_render_method = 'BLENDED'
    else:
        mat.blend_method = 'BLEND'
    
    plane.data.materials.append(mat)
