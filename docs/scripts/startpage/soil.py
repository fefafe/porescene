import zipfile
from dataclasses import replace

import _utility
import matplotlib.pyplot as plt
import numpy as np
import tifffile
from PIL import Image
from scipy import ndimage as ndi
from skimage.filters import apply_hysteresis_threshold
from skimage.morphology import remove_small_objects

import porescene.image as ps_image
import porescene.io as ps_io
from porescene.layout import LabelsAnnotation, SVGCanvas
from porescene.material import SOLID, VOID
from porescene.scene import Scene
from porescene.utility import CompassDirection, Orientation, svg2png, volume2mesh

PREVIEW = False
DO_PLOTS = False

FIGSHARE_ID = 1494710
FIGSHARE_URL = "https://ndownloader.figshare.com/files/2190742"

SLIDE_NAME = "soil"
SLIDE_NO = 16

PATH_DIR_SLIDE = _utility.PATH_TMP_DATA_CAROUSEL / f"figshare_{FIGSHARE_ID}_{SLIDE_NAME}"

VOXEL_SIZE = 15.8e-6  # [m]


# download the image data from Figshare
path_zip = _utility.download_file(FIGSHARE_URL, PATH_DIR_SLIDE / f"{FIGSHARE_ID}.zip")

# import the image slices and crop an ROI below the layer of resin on top of the sample
with zipfile.ZipFile(path_zip) as archive:
    img = np.stack(
        [np.asarray(Image.open(archive.open(i))) for i in sorted(archive.namelist())]
    )
roi = img[45:399, 238:592, 263:617]

# rotate image for visualization
roi = roi.swapaxes(0, 2)

# image segmentation, the gray value is about 50 for the resin that fills the pores and 85
# to 95 for the soil grains; a pore needs a core of resin or air to be told from the soil
smoothed = ndi.median_filter(roi, size=5)
void = apply_hysteresis_threshold(255 - smoothed, 255 - 60, 255 - 52)
void = remove_small_objects(void, max_size=200).astype("uint8")
solid = 1 - void
mineral = remove_small_objects(smoothed > 130, max_size=200).astype("uint8")
print(f"Resolved pore space: {float(void.mean()):.3f}")
print(f"Dense minerals: {float(mineral.mean()):.3f}")

# save extracted solid structure
tifffile.imwrite(PATH_DIR_SLIDE / f"{SLIDE_NAME}_solid.tif", solid, compression="zlib")

# plots to check segmentation
if DO_PLOTS:
    fig, ax = plt.subplots(2, 3, figsize=(15, 10))
    for col, i in enumerate([0, len(roi) // 2, len(roi) - 1]):
        ax[0, col].imshow(roi[i], cmap="gray")
        ax[0, col].set_title(f"slice {i}")
        ax[1, col].imshow(solid[i] + mineral[i])
    plt.show()

# generate surface meshes from binarized image, save them as binary PLY files
mesh = volume2mesh(solid - mineral, VOXEL_SIZE, name="solid")
path_file_solid_ply = ps_io.mesh2ply(PATH_DIR_SLIDE / f"{SLIDE_NAME}_solid.ply", mesh)
mesh = volume2mesh(void, VOXEL_SIZE, name="void")
path_file_void_ply = ps_io.mesh2ply(PATH_DIR_SLIDE / f"{SLIDE_NAME}_void.ply", mesh)
mesh = volume2mesh(mineral, VOXEL_SIZE, name="mineral")
path_file_mineral_ply = ps_io.mesh2ply(PATH_DIR_SLIDE / f"{SLIDE_NAME}_mineral.ply", mesh)

SOIL = replace(
    SOLID,
    name="CAROUSEL_SOIL",
    base_color="#70513A",
    metallic=0.0,
    roughness=0.85,
    subsurface=0.05,
    occlusion=0.30,
)
PORE = replace(
    VOID,
    name="CAROUSEL_PORE",
    base_color="#2A9D8F",
    roughness=0.55,
    specular=0.4,
    subsurface=0.05,
)
MINERAL = replace(SOIL, name="CAROUSEL_MINERAL", base_color="#E9A23B", roughness=0.5)

# render the soil with the dense minerals, then the pore space with the dense minerals
sc = Scene(extent=np.asarray(roi.shape) * VOXEL_SIZE)
_utility.configure_scene(sc, preview=PREVIEW)
sc.config_axes.unit_display = "MILLI"
sc.create_axes()
sc.create_solid(path_file_solid_ply, material=SOIL)
sc.create_solid(path_file_mineral_ply, name="mineral", material=MINERAL)
path_solid = sc.render(PATH_DIR_SLIDE.resolve() / f"{SLIDE_NAME}_solid.png", trim=False)
sc.remove_solid()
sc.create_void(path_file_void_ply, material=PORE)
path_void = sc.render(PATH_DIR_SLIDE.resolve() / f"{SLIDE_NAME}_void.png", trim=False)

# trim both renderings by their common margin and place them side by side
path_panels = PATH_DIR_SLIDE / f"{SLIDE_NAME}_panels.png"
ps_image.frames_trim([path_solid, path_void])
ps_image.img_side_by_side(path_solid, path_void, path_panels)

# add a legend below
legend = LabelsAnnotation(
    [
        (SOIL.base_color, "Soil matrix"),
        (PORE.base_color, "Pore space"),
        (MINERAL.base_color, "Dense minerals"),
    ]
)
legend.orientation = Orientation.HORIZONTAL
canvas = SVGCanvas(size=(32, 18.6))
canvas.add_image(path_panels)
canvas.add(legend, CompassDirection.SOUTH)
path_figure = svg2png(canvas.save(PATH_DIR_SLIDE / f"slide-{SLIDE_NO}.svg"), dpi=400)
path_figure.replace(_utility.PATH_DOCS_CAROUSEL_STARTPAGE / path_figure.name)
