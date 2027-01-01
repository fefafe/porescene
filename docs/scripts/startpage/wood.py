import zipfile
from dataclasses import replace

import _utility
import numpy as np
from PIL import Image
from skimage.morphology import remove_small_objects

import porescene.image as ps_image
import porescene.io as ps_io
from porescene.color import Color
from porescene.layout import LabelsAnnotation, SVGCanvas
from porescene.material import SOLID
from porescene.scene import Scene
from porescene.utility import CompassDirection, svg2png, volume2mesh

PREVIEW = False

ZENODO_ID = 16525101
ZENODO_FILES = {
    "pine": "Pinus sylvestris-binary data.zip",
    "poplar": "Populus-binary data.zip",
}

SLIDE_NAME = "wood"
SLIDE_NO = 12

PATH_DIR_SLIDE = _utility.PATH_TMP_DATA_CAROUSEL / f"zenodo_{ZENODO_ID}_{SLIDE_NAME}"

VOXEL_SIZES = {"pine": 0.9e-6, "poplar": 1.0e-6}  # [m]
ROI_SIZE = 440e-6  # [m]


paths_ply = {}
for name, voxel_size in VOXEL_SIZES.items():
    # download the image data from Zenodo
    path_zip = _utility.download_zenodo(ZENODO_ID, ZENODO_FILES[name], PATH_DIR_SLIDE)

    # import the slices of the binarized image in the order of their numbers
    with zipfile.ZipFile(path_zip) as archive:
        slices = [
            i
            for i in archive.namelist()
            if i.lower().endswith((".tif", ".tiff")) and not i.startswith("__MACOSX")
        ]
        slices = sorted(slices, key=lambda i: (len(i), i))
        img = np.stack(
            [np.asarray(Image.open(archive.open(i)).convert("L")) for i in slices]
        )

    # crop an ROI from the center, which has the same size in both woods
    n = round(ROI_SIZE / voxel_size)
    z, y, x = (np.array(img.shape) - n) // 2
    roi = img[z : z + n, y : y + n, x : x + n]

    # rotate image for visualization, so that the cut across the grain faces the camera
    roi = roi.transpose(2, 0, 1)

    # remove loose parts from the cell walls
    solid = remove_small_objects(roi > 0, max_size=200).astype("uint8")
    print(f"Cell walls of the {name}: {float(solid.mean()):.3f}")

    # generate surface mesh from binarized image, save it as binary PLY file
    mesh = volume2mesh(solid, voxel_size, name="solid")
    paths_ply[name] = ps_io.mesh2ply(PATH_DIR_SLIDE / f"{name}_solid.ply", mesh)

PINE = replace(
    SOLID,
    name="CAROUSEL_PINE",
    base_color="#E3B673",
    metallic=0.0,
    roughness=0.75,
    subsurface=0.05,
    occlusion=0.30,
)
POPLAR = replace(PINE, name="CAROUSEL_POPLAR", base_color="#F0E4CC")

# render the pine, then the poplar
sc = Scene(extent=np.full(3, ROI_SIZE))
_utility.configure_scene(sc, preview=PREVIEW)
sc.create_axes()
sc.create_solid(paths_ply["pine"], material=PINE)
path_pine = sc.render(PATH_DIR_SLIDE.resolve() / "pine.png", trim=False)
sc.remove_solid()
sc.create_solid(paths_ply["poplar"], material=POPLAR)
path_poplar = sc.render(PATH_DIR_SLIDE.resolve() / "poplar.png", trim=False)

# trim both renderings by their common margin and add a label below each of them, in the
# color of the wood as it appears in the rendering
ps_image.frames_trim([path_pine, path_poplar])
paths_panels = []
for path, color, label in [
    (path_pine, Color("#BF9F68"), "Pine"),
    (path_poplar, Color("#BFB8A4"), "Poplar"),
]:
    canvas = SVGCanvas(size=(16, 17.5))
    canvas.add_image(path)
    canvas.add(LabelsAnnotation([(color, label)]), CompassDirection.SOUTH)
    path_svg = canvas.save(PATH_DIR_SLIDE / f"{path.stem}_panel.svg")
    paths_panels.append(svg2png(path_svg, crop=False, dpi=400))

# place both panels side by side
path_figure = PATH_DIR_SLIDE / f"slide-{SLIDE_NO}.png"
ps_image.img_side_by_side(*paths_panels, path_figure)
ps_image.img_trim(path_figure)
path_figure.replace(_utility.PATH_DOCS_CAROUSEL_STARTPAGE / path_figure.name)
