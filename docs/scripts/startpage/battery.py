from dataclasses import replace

import _utility
import matplotlib.pyplot as plt
import numpy as np
import tifffile
from scipy import ndimage as ndi
from skimage.filters import threshold_otsu
from skimage.morphology import remove_small_objects

import porescene.io as ps_io
from porescene.material import SOLID
from porescene.scene import Scene
from porescene.utility import volume2mesh

PREVIEW = False
DO_PLOTS = False

ZENODO_ID = 12633623
ZENODO_FILE = "case3_target.tif"

SLIDE_NAME = "battery"
SLIDE_NO = 15

PATH_DIR_SLIDE = _utility.PATH_TMP_DATA_CAROUSEL / f"zenodo_{ZENODO_ID}_{SLIDE_NAME}"

VOXEL_SIZE = 128e-9  # [m]


# download the image data from Zenodo
path_img = _utility.download_zenodo(ZENODO_ID, ZENODO_FILE, PATH_DIR_SLIDE)

# import the image and crop an ROI that lies within the cylindrical field of view
img = tifffile.imread(path_img, key=range(71, 407))
roi = img[:, 8:344, 72:408]

# rotate image for visualization
roi = roi.swapaxes(0, 2)

# image segmentation, the solid is the active material
smoothed = ndi.median_filter(roi, size=3)
threshold = threshold_otsu(smoothed)
solid = remove_small_objects(smoothed > threshold, max_size=200).astype("uint8")
print(f"Threshold: {threshold}")
print(f"Active material: {float(solid.mean()):.3f}")

# save extracted solid structure
tifffile.imwrite(PATH_DIR_SLIDE / f"{SLIDE_NAME}_solid.tif", solid, compression="zlib")

# plots to check segmentation
if DO_PLOTS:
    fig, ax = plt.subplots(2, 3, figsize=(15, 10))
    for col, i in enumerate([0, len(roi) // 2, len(roi) - 1]):
        ax[0, col].imshow(roi[i], cmap="gray")
        ax[0, col].set_title(f"slice {i}")
        ax[1, col].imshow(solid[i])
    plt.show()

# generate surface mesh from binarized image, save it as binary PLY file
mesh = volume2mesh(solid, VOXEL_SIZE, name="solid")
path_file_solid_ply = ps_io.mesh2ply(PATH_DIR_SLIDE / f"{SLIDE_NAME}_solid.ply", mesh)

CATHODE = replace(
    SOLID,
    name="CAROUSEL_CATHODE",
    base_color="#B96B4B",
    metallic=0.25,
    roughness=0.50,
    subsurface=0.05,
    occlusion=0.30,
)

sc = Scene(extent=np.asarray(roi.shape) * VOXEL_SIZE)
_utility.configure_scene(sc, preview=PREVIEW)
sc.create_axes()
sc.create_solid(path_file_solid_ply, material=CATHODE)
path_figure = sc.render(PATH_DIR_SLIDE.resolve() / f"slide-{SLIDE_NO}.png", trim=True)
path_figure.replace(_utility.PATH_DOCS_CAROUSEL_STARTPAGE / path_figure.name)
