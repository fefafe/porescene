import _utility
import numpy as np
from scipy.spatial import KDTree

import porescene.image as ps_image
from porescene.color.gradient import DiscreteGradient
from porescene.color.palette import Colormap, Palette
from porescene.layout import DiscreteGradientAnnotation, SVGCanvas
from porescene.scene import Scene
from porescene.utility import CompassDirection, Orientation, svg2png

PREVIEW = False

ZENODO_ID = 13987973
ZENODO_FILE = "generic-start-pebs.csv"

SLIDE_NAME = "dem_pebbles"
SLIDE_NO = 17

PATH_DIR_SLIDE = _utility.PATH_TMP_DATA_CAROUSEL / f"zenodo_{ZENODO_ID}_{SLIDE_NAME}"

RADIUS = 0.03  # [m]
ROI_SIZE = 1.2  # [m]
ROI_ORIGIN = np.array([-0.6, -0.6, 2.4])  # [m]


# download the pebble positions from Zenodo
path_csv = _utility.download_zenodo(ZENODO_ID, ZENODO_FILE, PATH_DIR_SLIDE)

# import the positions of all pebbles
pos = np.loadtxt(path_csv, delimiter=",", skiprows=1)

# count the contacts of each pebble within the entire bed, with a tolerance of 5 %
contacts = KDTree(pos).query_ball_point(pos, 1.05 * 2 * RADIUS, return_length=True) - 1

# crop an ROI, keeping only pebbles that lie entirely within it
pos = pos - ROI_ORIGIN
mask = np.all((pos >= RADIUS) & (pos <= ROI_SIZE - RADIUS), axis=1)
pos, contacts = pos[mask], contacts[mask]
print(f"Pebbles: {len(pos)}")
print(f"Mean coordination number: {contacts.mean():.2f}")

# render the pebbles, colored by their coordination number
sc = Scene(extent=np.full(3, ROI_SIZE))
_utility.configure_scene(sc, preview=PREVIEW)
sc.n_segments = 64
sc.create_axes()
sc.create_spheres(pos, np.full(len(pos), RADIUS))
colors = Palette.load(Colormap.TURBO).subset(contacts.max() + 1)
sc.apply_colors("Spheres", DiscreteGradient(colors, 0, contacts.max())(contacts))
path_pebbles = sc.render(PATH_DIR_SLIDE.resolve() / f"{SLIDE_NAME}.png", trim=True)

# add a colorbar to the right
cb = DiscreteGradientAnnotation(colors, [str(i) for i in range(len(colors))])
cb.heading = "Coordination number [–]"
cb.orientation = Orientation.VERTICAL
canvas = SVGCanvas().add(cb, CompassDirection.EAST)
path_cb = svg2png(canvas.save(PATH_DIR_SLIDE / f"{SLIDE_NAME}_colorbar.svg"))
path_figure = ps_image.compose_colorbar(
    path_pebbles, path_cb, CompassDirection.EAST, Orientation.VERTICAL
)
path_figure.replace(_utility.PATH_DOCS_CAROUSEL_STARTPAGE / f"slide-{SLIDE_NO}.png")
