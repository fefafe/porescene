import zipfile
from dataclasses import replace

import _utility
import numpy as np
from skimage.morphology import remove_small_objects

import porescene.io as ps_io
from porescene.material import SOLID
from porescene.scene import Scene
from porescene.utility import volume2mesh

PREVIEW = False

ZENODO_ID = 17780831
ZENODO_FILE = "PTL.zip"
ZIP_MEMBER = "img@binarized_res@205x500x500_vxl@3.9x3.9x3.9_uint8.raw"

SLIDE_NAME = "titanium_felt"
SLIDE_NO = 4

PATH_DIR_SLIDE = _utility.PATH_TMP_DATA_CAROUSEL / f"zenodo_{ZENODO_ID}_{SLIDE_NAME}"

VOXEL_SIZE = 3.9e-6  # [m]


# download the image data from Zenodo
path_zip = _utility.download_zenodo(ZENODO_ID, ZENODO_FILE, PATH_DIR_SLIDE)

# import the binarized image, solid = 1 and pore space = 0
with zipfile.ZipFile(path_zip) as archive:
    voxels = np.frombuffer(archive.read(ZIP_MEMBER), dtype="uint8")

# the thickness of the felt can be the slowest or the fastest axis of the file, but only
# with the right order do neighboring voxels resemble each other
orders = {
    "slowest": voxels.reshape(205, 500, 500),
    "fastest": voxels.reshape(500, 500, 205).transpose(2, 1, 0),
}
order = min(orders, key=lambda i: np.mean(orders[i][:, 1:] != orders[i][:, :-1]))
print(f"Thickness is the {order} axis")

# rotate image for visualization
img = orders[order].swapaxes(0, 2)

# remove noise from the solid
solid = remove_small_objects(img > 0, max_size=200).astype("uint8")
print(f"Porosity: {1 - float(solid.mean()):.3f}")

# generate surface mesh from binarized image, save it as binary PLY file
mesh = volume2mesh(solid, VOXEL_SIZE, name="solid")
path_file_solid_ply = ps_io.mesh2ply(PATH_DIR_SLIDE / f"{SLIDE_NAME}_solid.ply", mesh)

TITANIUM = replace(
    SOLID,
    name="CAROUSEL_TITANIUM",
    base_color="#D3D1CB",
    metallic=0.40,
    roughness=0.45,
    subsurface=0.0,
    sheen=0.0,
    occlusion=0.30,
)

sc = Scene(extent=np.asarray(solid.shape) * VOXEL_SIZE)
_utility.configure_scene(sc, preview=PREVIEW)
sc.create_axes()
sc.create_solid(path_file_solid_ply, material=TITANIUM)
path_figure = sc.render(PATH_DIR_SLIDE.resolve() / f"slide-{SLIDE_NO}.png", trim=True)
path_figure.replace(_utility.PATH_DOCS_CAROUSEL_STARTPAGE / path_figure.name)
