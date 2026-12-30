Network from OpenPNM
====================

PoreScene visualizes pore networks, it does not simulate them. The network and the fields
on it usually come out of a pore network modeling package, and `OpenPNM
<https://openpnm.org>`_ :footcite:p:`2016_gostick_OpenPNM` is the widely used open-source
one for Python. This example runs the whole chain in a single script: it builds a network
with OpenPNM, solves a transient diffusion problem on it, hands the geometry and the
results over to PoreScene with :meth:`~porescene.model.PoreNetwork.from_openpnm`, renders
five states of the solution on one color scale, and arranges them with a common colorbar
into one figure with `svgsubfig <https://github.com/fefafe/svgsubfig>`_.

.. note::

   Besides PoreScene, this example needs two packages that PoreScene does not depend on.
   OpenPNM is never imported by PoreScene itself --
   :meth:`~porescene.model.PoreNetwork.from_openpnm` reads any mapping that uses
   OpenPNM's property names -- and svgsubfig only serves the last step. Install both with

   .. code-block:: console

      uv pip install openpnm svgsubfig

   Converting the finished figure to PDF and PNG additionally needs
   `Inkscape <https://inkscape.org>`_ on the ``PATH``; without it, the SVG figure is
   written all the same.

.. figure:: ../_static/image/example/figure-openpnm.png
   :alt: Five renderings of a cubic pore network colored by concentration, labeled with the times 0, 0.1, 0.25, 0.5 and 1 second, with a horizontal colorbar from 0 to 1 below them
   :figclass: ps-figure

   The result: a diffusion front entering a cubic pore network from its left face, shown at
   five points in time on one color scale, with the common colorbar underneath.

Step-by-step guide
------------------

1. Import required modules
^^^^^^^^^^^^^^^^^^^^^^^^^^

Make sure to have ``porescene``, :mod:`openpnm` and ``svgsubfig`` installed (see
:doc:`../installation` and the note above). At first, required modules need to be
imported:

.. code-block:: python

   import json
   import shutil
   from pathlib import Path

   import numpy as np
   import openpnm as op
   import svgsubfig.utility as util_svg
   from svgsubfig import SVGSubFigure

   from porescene import image, worker
   from porescene.color.palette import Colormap, Palette
   from porescene.config import QuantityConfiguration
   from porescene.layout import SmoothGradientAnnotation, SVGCanvas
   from porescene.model import PoreNetwork, PoreNetworkQuantity, PoreNetworkState
   from porescene.scene import Scene
   from porescene.utility import (
       CompassDirection,
       InterpolationType,
       Orientation,
       colorbar_ticks,
       px2cm,
       tick_labels,
   )

:mod:`openpnm` builds the network and solves the transport problem, and
:class:`~porescene.model.PoreNetwork` takes over the result, together with a
:class:`~porescene.model.PoreNetworkState` for each point in time that holds the field
values in a :class:`~porescene.model.PoreNetworkQuantity`. The rendering is the same as in
the :doc:`network states <network_state>` example: :class:`~porescene.scene.Scene`,
:class:`~porescene.config.QuantityConfiguration` and the helpers of
:mod:`~porescene.worker`. The rest is for the figure: the colorbar is drawn with
:class:`~porescene.layout.SmoothGradientAnnotation` on an
:class:`~porescene.layout.SVGCanvas`, and ``svgsubfig`` arranges the renders and the
colorbar into the finished figure.


2. Set utility variables
^^^^^^^^^^^^^^^^^^^^^^^^

The output directory is named after the script, as in the other examples. There is no
input data to read this time, since the network is generated. Instead, the parameters of
the network, the points in time to show and the quality of the renders are set up front:

.. code-block:: python

   # repository root, so the example runs from any working directory
   pth_root = Path(__file__).resolve().parents[1]

   # output directory, named after this example
   pth_out = pth_root / "tmp" / "example" / Path(__file__).stem
   pth_out.mkdir(parents=True, exist_ok=True)

   # [m] distance between two neighboring pores of the cubic lattice
   spacing = 1e-5

   # number of pores along each axis
   shape = (10, 10, 10)

   # [s] points in time the network is shown at
   times = (0.0, 0.1, 0.25, 0.5, 1.0)

   # [px] edge length of the rendered images, kept small to keep the example quick; use the
   # default of 4096 and a higher sample count for a figure to be published
   size_image = 1000
   samples = 128

   # [cm] margin kept around the colorbar, so the strokes on its outline are not clipped
   margin = 0.1

The lattice of ``10 × 10 × 10`` pores with a spacing of 10 µm spans a domain of 100 µm,
which is also the size of the sample the other examples work on. The times are picked from
the first second of the simulation, in which the front moves through the network.

.. tip::

   The renders are kept small -- 1000 px at 128 samples -- so the script runs in a minute
   or two on a machine without a GPU. Leave
   :attr:`~porescene.config.ImageConfiguration.width`,
   :attr:`~porescene.config.ImageConfiguration.height` and
   :attr:`~porescene.config.RenderConfiguration.samples` at their defaults for a figure
   that is to be published.


3. Build the pore network with OpenPNM
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

OpenPNM creates the lattice of pores and the throats between them. A network is a
dictionary of numpy arrays whose keys are named ``pore.<property>`` and
``throat.<property>``, and the pore and throat sizes are stored as *diameters*:

.. code-block:: python

   # OpenPNM builds the lattice of pores and the throats between them
   net = op.network.Cubic(shape=shape, spacing=spacing)

   # a random pore size makes the network irregular, throats are half as wide as the
   # narrower one of the two pores they connect
   rng = np.random.default_rng(seed=1)
   conns = net["throat.conns"]
   d_pore = rng.uniform(0.4, 0.8, net.Np) * spacing
   net["pore.diameter"] = d_pore
   net["throat.diameter"] = 0.5 * np.minimum(d_pore[conns[:, 0]], d_pore[conns[:, 1]])

``throat.conns`` lists the two pores every throat connects, which is what sizes each
throat here. Then the geometric properties the transport model builds on are added, as
OpenPNM models:

.. code-block:: python

   # geometric properties the transport model builds on
   net.add_model(propname="pore.volume", model=op.models.geometry.pore_volume.sphere)
   net.add_model(
       propname="throat.length",
       model=op.models.geometry.throat_length.spheres_and_cylinders,
   )
   net.add_model(
       propname="throat.diffusive_size_factors",
       model=op.models.geometry.diffusive_size_factors.spheres_and_cylinders,
   )

.. tip::

   Nothing here is specific to a cubic lattice. Any OpenPNM network works, for example one
   extracted from a tomographic image with `PoreSpy <https://porespy.org>`_, which
   produces OpenPNM networks. Where its sizes are named differently, the ``keys`` argument
   of :meth:`~porescene.model.PoreNetwork.from_openpnm` points the import to them, see
   step 5.


4. Solve the transient diffusion
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

A phase carries the diffusivity, and a model turns it into the conductance of every throat.
The algorithm then solves for the concentration of every pore over time:

.. code-block:: python

   # a dissolved species, here with the diffusivity of a small molecule in water
   phase = op.phase.Phase(network=net)
   phase["pore.diffusivity"] = 1e-9  # [m²/s]
   phase.add_model(
       propname="throat.diffusive_conductance",
       model=op.models.physics.diffusive_conductance.generic_diffusive,
   )

   # the network starts out empty and is fed from the left face, where the concentration
   # is held at one
   alg = op.algorithms.TransientFickianDiffusion(network=net, phase=phase)
   alg.set_value_BC(pores=net.pores("left"), values=1.0)
   alg.run(x0=0.0, tspan=(0, max(times)), saveat=0.01)

   # the solution of every saved time step, one column each, and callable at any time
   solution = alg.soln["pore.concentration"]

The boundary condition is set on the pores that OpenPNM labels ``left``, the labels of a
cubic network being ``left``, ``right``, ``front``, ``back``, ``bottom`` and ``top``. The
concentration is a relative one, held at ``1`` at the left face, starting from ``0``
everywhere else.

.. note::

   OpenPNM may print a warning that the *PARDISO solver is not installed* and that
   simulations will be slow. The problem here is small enough to be solved without it.


5. Hand the results over to PoreScene
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

:meth:`PoreNetwork.from_openpnm() <porescene.model.PoreNetwork.from_openpnm>` takes the
geometry and the connectivity of the OpenPNM network:

.. code-block:: python

   # geometry and connectivity of the OpenPNM network; the domain size is given, since
   # OpenPNM does not store one
   pn = PoreNetwork.from_openpnm(net, extent=np.array(shape) * spacing)

The import takes care of what differs between the two worlds:

- OpenPNM stores *diameters*, :class:`~porescene.model.PoreNetwork` stores *radii*, so
  ``pore.diameter`` and ``throat.diameter`` are halved.
- OpenPNM indices are ``0``-based already, so nothing is shifted, unlike when importing
  from a ``.mat`` file with :meth:`~porescene.model.PoreNetwork.from_mat`.
- The boundary labels, which OpenPNM keeps as boolean masks over all pores, become the
  index arrays :attr:`~porescene.model.PoreNetwork.pores_left`,
  :attr:`~porescene.model.PoreNetwork.pores_right` and so on.
- The coordination number and the neighbors of every pore are worked out from the
  connectivity.

The ``extent`` is passed explicitly because OpenPNM does not store the size of the domain.
Left out, it is estimated from the pore spheres, which is only exact if they reach the
faces of the domain; here, the pores are smaller than the spacing, so the estimate would
fall short.

.. tip::

   Properties are looked up by OpenPNM's default names, and missing ones are skipped. The
   ``keys`` argument points the import elsewhere, e.g.
   ``keys={"pore_diameter": "pore.equivalent_diameter"}`` for the pore size a PoreSpy
   extraction provides. A network without a pore or throat diameter is imported all the
   same, with a warning, but its pores or throats cannot be drawn without a radius.

Only the network is imported, not what was computed on it, so the states are added by
hand: one per point in time, each holding the concentration of the pores and of the
throats.

.. code-block:: python

   # one state per point in time
   for no, t in enumerate(times):
       c_pores = np.array(solution(t))

       # OpenPNM solves for the pores only, a throat takes the mean of the two pores it
       # connects
       c_throats = c_pores[pn.tnp].mean(axis=1)

       # a concentration front moves smoothly, so values between two states are blended
       concentration = PoreNetworkQuantity("concentration", InterpolationType.LINEAR)
       concentration.set_data(c_pores, c_throats)

       pn.add_state(PoreNetworkState([concentration], no=no, time_point=t))

``solution(t)`` evaluates the concentration at time ``t``. OpenPNM solves for the pores
only, so a throat is given the mean of the two pores it connects, read from the
connectivity :attr:`~porescene.model.PoreNetwork.tnp`. A state is identified by its
:attr:`~porescene.model.PoreNetworkState.no` and knows its physical
:attr:`~porescene.model.PoreNetworkState.time_point`, which is what
:meth:`~porescene.model.PoreNetwork.state_at` and
:meth:`~porescene.model.PoreNetwork.frames` resample the series along. The
:class:`~porescene.utility.InterpolationType` of the quantity decides how its values are
resolved between two states: the front moves smoothly, so they are blended
linearly.


6. Scene setup
^^^^^^^^^^^^^^

The scene is created from the extent of the network. The size and the quality of the
renders are set on it, and the axes are switched off, since the images end up only a few
centimeters wide, too small for their labels:

.. code-block:: python

   # initialize scene
   sc = Scene(pn.extent)
   sc.config_image.width = size_image
   sc.config_image.height = size_image
   sc.config_render.samples = samples

   # the images end up a few centimeters wide, too small for the labels of axes
   sc.config_scene.enable_axes = False

The concentration is configured as in the :doc:`network states <network_state>` example,
except for the colorbar, which lies horizontally at the bottom of the figure this time:

.. code-block:: python

   # settings for concentration visualizations
   sc.config_scene.add_quantity(
       QuantityConfiguration(
           "concentration",  # key that should match with the quantity of the states
           Palette.load(Colormap.MATTER).all(),  # colormap
           heading="Concentration [–]",  # colorbar label
           orientation=Orientation.HORIZONTAL,  # colorbar orientation
           align=CompassDirection.SOUTH,  # colorbar position around the rendering
           precision=2,  # precision of colorbar ticks
           # the concentration is relative to the one at the left face
           limit_lower=0,
           limit_upper=1,
       )
   )

   # add cylinders and spheres to the scene
   worker.build_structure(sc, pn)

The limits are pinned to ``[0, 1]``, so every state is colored on one and the same scale and
the colorbar of step 8 can read them off the configuration.


7. Render the states
^^^^^^^^^^^^^^^^^^^^

Every state is rendered with :func:`~porescene.worker.make_state_quantity`. The images
end up side by side in one figure, so they must not be trimmed to their own content, which
would move the network about from image to image. They stay on a common canvas instead, and
:func:`~porescene.image.frames_trim` removes the empty border they all share:

.. code-block:: python

   # the images are put side by side, so none of them is trimmed to its own content: they
   # stay on a common canvas and line up
   pth_states = [
       worker.make_state_quantity(
           pth_out, pn, sc, "concentration", no_state=state.no, trim=False
       )
       for state in pn
   ]

   # remove the empty border all of them share, which leaves them equal in size
   image.frames_trim(pth_states)

Each border is cropped by the smallest margin found on it across the whole series, so the
network stays put while the empty border goes away, and the images are equal in size.


8. Draw the colorbar
^^^^^^^^^^^^^^^^^^^^

A colorbar that serves as part of a figure should be nothing but the colorbar.
:func:`~porescene.worker.make_colorbar` draws one onto a sheet that is meant to be joined
to a single render, so it is built by hand here, as in the :doc:`standalone colorbar
<colorbar>` example, with the colors, the heading and the orientation taken from the
configuration of the quantity:

.. code-block:: python

   conf = sc.config_scene["concentration"]

   # ticks spread evenly between the limits the states were colored on
   ticks = tick_labels(colorbar_ticks(conf.limit_lower, conf.limit_upper, num_ticks=5))

   cb = SmoothGradientAnnotation(conf.colors, ticks)
   cb.heading = conf.heading
   cb.orientation = conf.orientation

   canvas = SVGCanvas(padding=(margin,) * 4)
   canvas.add(cb, conf.align)

   # the canvas is shrunk onto the colorbar, so the file holds nothing else and the figure
   # below has no empty space around it; the box is read only after the colorbar is added,
   # since the edge it sits at decides which sides its ticks and heading take
   box = cb.bbox()
   canvas.size = (px2cm(box.width) + 2 * margin, px2cm(box.height) + 2 * margin)
   pth_cb = canvas.save(pth_out / "cb-concentration.svg")

The colorbar is saved as SVG, so it stays sharp at any size in the finished figure.


9. Compose the figure
^^^^^^^^^^^^^^^^^^^^^

``svgsubfig`` arranges images into a figure, and is configured by a JSON file. Image paths
in it are relative to the directory of the file, and all the images are in ``pth_out``:

.. code-block:: python

   # svgsubfig is configured by a JSON file; image paths are relative to its directory
   config_figure = {
       "width": 170,  # [mm]
       "gap-between": 4,  # [mm] between the images of the row
       "gap-label": 2,  # [mm] between the images and their labels
       "gap-margin": 3,  # [mm] between the images and the colorbar
       "font-size": 8,  # [pt]
       "font-family": "Arial, Helvetica, sans-serif",
       # the five states form one row, labeled (a), (b), ... with their time
       "images": [[pth.name for pth in pth_states]],
       "description": [[f"t = {t:g} s" for t in times]],
       # an image in the margin belongs to all subimages: the common colorbar, unlabeled
       # and at a width of its own, since the renders carry no physical size to scale it by
       "margin": {"bottom": {"image": pth_cb.name, "width": 45}},  # [mm]
   }
   pth_config = pth_out / "figure.json"
   pth_config.write_text(json.dumps(config_figure, indent=4), encoding="utf-8")

   pth_figure = pth_config.with_suffix(".svg")
   SVGSubFigure.from_json(pth_config).save(pth_figure)

   # PDF and PNG versions of the figure, if Inkscape is there to convert it
   if shutil.which("inkscape"):
       util_svg.convert_svg(pth_figure)

An array of images forms a row, and an array of such arrays several of them; the five states
make up one row, each labeled ``(a)``, ``(b)`` and so on followed by its description. An
image in the ``margin`` belongs to all of the subimages and carries no label, which is what
a common colorbar needs. Its width is given in millimeters, since a margin image is
otherwise scaled by its physical size, which a render does not have.

The script ends with the figure in ``tmp/example/network_openpnm/``: ``figure.svg``, which
embeds the renders, and -- with Inkscape at hand -- ``figure.pdf`` and ``figure.png`` --
the result shown at the top of this page. The individual renders and the colorbar remain
there as well, for use elsewhere.

.. tip::

   The subfigure labels, their typeface and the gaps are all set in the JSON file; see the
   `svgsubfig documentation <https://github.com/fefafe/svgsubfig>`_ for the rest of its
   options, such as several rows or a colorbar at another side.


Full script
-----------

The complete example, also available on GitHub:
`examples/network_openpnm.py <https://github.com/fefafe/porescene/blob/main/examples/network_openpnm.py>`_.

.. literalinclude:: ../../../examples/network_openpnm.py
   :language: python
   :caption: examples/network_openpnm.py
   :linenos:


References
----------

.. footbibliography::
