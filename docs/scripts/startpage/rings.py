import _utility
import numpy as np

import porescene.image as ps_image
import porescene.io as ps_io
from porescene.color.gradient import SmoothGradient
from porescene.color.palette import Colormap, Palette
from porescene.layout import SmoothGradientAnnotation, SVGCanvas
from porescene.scene import Scene
from porescene.utility import CompassDirection, Mesh, Orientation, svg2png

PREVIEW = False

ZENODO_ID = 8196558
ZENODO_FILE = "FixedBed.stl"

SLIDE_NAME = "rings"
SLIDE_NO = 18

PATH_DIR_SLIDE = _utility.PATH_TMP_DATA_CAROUSEL / f"zenodo_{ZENODO_ID}_{SLIDE_NAME}"

NUM_RINGS = 100


# download the surface mesh of the packed bed from Zenodo
path_file_bed_stl = _utility.download_zenodo(ZENODO_ID, ZENODO_FILE, PATH_DIR_SLIDE)

# read the triangles of the binary STL file, ring by ring, and convert them from mm to m
triangles = np.fromfile(
    path_file_bed_stl,
    dtype=[("normal", "<f4", 3), ("vertices", "<f4", (3, 3)), ("attribute", "<u2")],
    offset=84,
)["vertices"].astype(float)
triangles *= 1e-3
lower = triangles.min(axis=(0, 1))
upper = triangles.max(axis=(0, 1))
rings = (triangles - lower).reshape(NUM_RINGS, -1, 3, 3)
print(f"Size: {np.round((upper - lower) * 1e3, 1)} mm")

# find the axis of each ring, the direction that its surface faces the least
a, b, c = np.moveaxis(rings, 2, 0)
normals = np.cross(b - a, c - a)
areas = np.linalg.norm(normals, axis=2, keepdims=True)
axes = np.linalg.eigh(normals.swapaxes(1, 2) @ (normals / areas))[1][:, :, 0]

# measure the tilt of the rings against the axis of the tube
tilt = np.degrees(np.arccos(np.minimum(abs(axes[:, 2]), 1)))
print(f"Tilt: {np.sum(tilt < 15)} rings upright, {np.sum(tilt > 75)} rings lying")

# save the rings as OBJ file
meshes = []
for i, ring in enumerate(rings, start=1):
    vertices, faces = np.unique(ring.reshape(-1, 3), axis=0, return_inverse=True)
    meshes.append(Mesh(vertices, faces.reshape(-1, 3), name=f"label_{i}"))
path_file_rings_obj = ps_io.mesh2obj(PATH_DIR_SLIDE / f"{SLIDE_NAME}.obj", meshes)

# render the rings, colored by their tilt
colors = Palette.load(Colormap.VIRIDIS).all()
sc = Scene(extent=upper - lower)
_utility.configure_scene(sc, preview=PREVIEW)
sc.create_axes()
sc.create_clusters(path_file_rings_obj)
sc.apply_colors("Clusters", SmoothGradient(colors, 0, 90)(tilt))
path_rings = sc.render(PATH_DIR_SLIDE.resolve() / f"{SLIDE_NAME}.png", trim=True)

# add a colorbar to the right
cb = SmoothGradientAnnotation(colors, ["0", "30", "60", "90"])
cb.heading = "Tilt against tube axis [°]"
cb.orientation = Orientation.VERTICAL
canvas = SVGCanvas().add(cb, CompassDirection.EAST)
path_cb = svg2png(canvas.save(PATH_DIR_SLIDE / f"{SLIDE_NAME}_colorbar.svg"))
path_figure = ps_image.compose_colorbar(
    path_rings, path_cb, CompassDirection.EAST, Orientation.VERTICAL
)
path_figure.replace(_utility.PATH_DOCS_CAROUSEL_STARTPAGE / f"slide-{SLIDE_NO}.png")
