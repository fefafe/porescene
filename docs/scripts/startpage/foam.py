import zipfile
from dataclasses import replace
from pathlib import Path

import _utility
import bpy
import numpy as np
from mathutils import Matrix, Vector

from porescene.material import SOLID
from porescene.scene import Scene

PREVIEW = False

ZENODO_ID = 6521710
ZENODO_FILE = "Repository.zip"
ZIP_MEMBER = "Repository/STLs/10ppi_OCF/meshUP.stl"

SLIDE_NAME = "foam"
SLIDE_NO = 13

PATH_DIR_SLIDE = _utility.PATH_TMP_DATA_CAROUSEL / f"zenodo_{ZENODO_ID}_{SLIDE_NAME}"


# download the data archive from Zenodo (1.7 GB), extract the unprocessed surface mesh
path_zip = _utility.download_zenodo(ZENODO_ID, ZENODO_FILE, PATH_DIR_SLIDE)
with zipfile.ZipFile(path_zip) as archive:
    path_file_solid_stl = Path(archive.extract(ZIP_MEMBER, PATH_DIR_SLIDE))

# import the triangles of the binary STL file
triangles = np.fromfile(
    path_file_solid_stl,
    dtype=[("normal", "<f4", 3), ("vertices", "<f4", (3, 3)), ("attribute", "<u2")],
    offset=84,
)
print(f"Triangles: {len(triangles)}")

# bounding box of the mesh
lower = triangles["vertices"].min(axis=(0, 1))
upper = triangles["vertices"].max(axis=(0, 1))

ALUMINUM = replace(
    SOLID,
    name="CAROUSEL_ALUMINUM",
    base_color="#C9D2DC",
    metallic=0.85,
    roughness=0.30,
    subsurface=0.0,
    sheen=0.0,
    occlusion=0.25,
)

sc = Scene(extent=upper - lower)
_utility.configure_scene(sc, preview=PREVIEW)

# add the mesh, moved so that its bounding box starts at the origin of the axes
sc.create_solid(path_file_solid_stl, material=ALUMINUM)
bpy.data.objects["solid"].location = sc.shift - lower * sc.scale

# add only the z axis
sc.config_axes.label_x = ""
sc.config_axes.label_y = ""
sc.config_axes.enable_ticks = (False, False, True)
sc.create_axes()
bpy.data.objects.remove(bpy.data.objects["axis_x"])
bpy.data.objects.remove(bpy.data.objects["axis_y"])

# turn the axis to face the camera, with its ticks pointing to the left of the image
yaw = Matrix.Rotation(bpy.data.objects["Camera"].rotation_euler.z - np.pi, 4, "Z")
left = yaw @ Vector((1, 0, 0))

# move the axis next to the left edge of the foam, at the depth of the center of the foam
center = (lower + upper) / 2
reach = ((triangles["vertices"] - center) @ np.array(left, dtype="float32")).max()
foot = Vector(sc.shift + (center - lower) * sc.scale)
foot += left * (reach * sc.scale + 2 * sc.config_axes.tick_length)
pivot = bpy.data.objects["axis_z"].location.copy()
foot.z = pivot.z = 0
for obj in bpy.data.collections["Axes"].objects:
    obj.matrix_basis = (
        Matrix.Translation(foot) @ yaw @ Matrix.Translation(-pivot) @ obj.matrix_basis
    )

path_figure = sc.render(PATH_DIR_SLIDE.resolve() / f"slide-{SLIDE_NO}.png", trim=True)
path_figure.replace(_utility.PATH_DOCS_CAROUSEL_STARTPAGE / path_figure.name)
