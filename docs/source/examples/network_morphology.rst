Network morphology
==================

Beyond its topology, a pore network also carries the *morphology* of the void space:
the size of every pore and every throat. PoreScene can map such a per-element quantity
onto the stick-and-ball geometry, coloring each sphere and cylinder by its own value and
compositing a matching colorbar, so the pore- and throat-size distribution can be read
straight off the render.

This example loads a pore network from a MATLAB file, configures its ``radius`` quantity
with a colormap, and builds the stick-and-ball geometry. It then renders the network
twice: once with every pore and throat colored by radius, and once with the pores hidden
and the solid phase added, so the throats can be seen running through the material they
connect.

This tutorial builds on the :doc:`network topology <network_topology>` example and reuses
the same pore network extracted from the freeze-dried sugar solution captured with X-ray
micro-computed tomographic imaging :footcite:p:`2025_faber_Porescale`, available in
PoreScene's repository on GitHub:
`data/pnm.mat <https://github.com/fefafe/porescene/tree/main/data>`_

.. figure:: ../_static/image/example/cylinder-radius+sphere-radius+axes.png
   :alt: Pore network in stick-and-ball representation with pores and throats colored by radius
   :figclass: ps-figure

   The first render: the pore network in stick-and-ball representation, with every pore
   and throat colored by its radius, on-scale axes and the matching colorbar.

Step-by-step guide
------------------

1. Import required modules
^^^^^^^^^^^^^^^^^^^^^^^^^^

Make sure to have ``porescene`` installed (see :doc:`../installation`). At first, required modules need to be imported:

.. code-block:: python

   import json
   from pathlib import Path

   from porescene import image, worker
   from porescene.color.palette import Colormap, Palette
   from porescene.config import QuantityConfiguration
   from porescene.model import PoreNetwork
   from porescene.scene import Scene
   from porescene.utility import CompassDirection, Orientation

:class:`~porescene.model.PoreNetwork` holds the pore and throat data, while
:class:`~porescene.scene.Scene` sets up the rendering stage. Module
:mod:`~porescene.worker` provides the high-level helpers that build the stick-and-ball
geometry and render it colored by radius. :class:`~porescene.color.palette.Palette` and
:class:`~porescene.color.palette.Colormap` supply the gradient colors, and
:class:`~porescene.config.QuantityConfiguration` describes how the ``radius`` quantity is
colored and labelled -- with :class:`~porescene.utility.Orientation` and
:class:`~porescene.utility.CompassDirection` placing the colorbar. File paths and
directories are handled throughout PoreScene with the built-in :mod:`pathlib` module, and
:mod:`json` reads the variable mapping.


2. Set utility variables
^^^^^^^^^^^^^^^^^^^^^^^^

After that, the directory holding the input data and the directory receiving the
rendered images are specified:

.. code-block:: python

   # repository root, so the example runs from any working directory
   pth_root = Path(__file__).resolve().parents[1]

   # input data directory
   pth_data = pth_root / "data"

   # output directory, named after this example
   pth_out = pth_root / "tmp" / "example" / Path(__file__).stem
   pth_out.mkdir(parents=True, exist_ok=True)

Both paths are resolved from the location of the script itself, so the example runs from
any working directory. ``pth_data`` holds the input files -- the pore network and the
solid mesh -- and is only ever read from, while everything the example writes goes to
``pth_out``, a folder named after the script: ``tmp/example/network_morphology/``.


3. Load the pore network
^^^^^^^^^^^^^^^^^^^^^^^^

The network is stored in a MATLAB file. Because the variable names inside such a file
differ from project to project, :meth:`~porescene.model.PoreNetwork.from_mat` takes a
mapping from PoreScene's attribute names to the variable names in the file. That mapping
lives in ``map_vars.json`` and is loaded first:

.. code-block:: python

   # load variable mapping for variable import from .mat file
   with open(pth_data / "map_vars.json") as f:
       map_vars = json.load(f)

   # load pore network data from MAT file
   pn = PoreNetwork.from_mat(pth_data / "pnm.mat", map_vars["data_network"])

The loaded :class:`~porescene.model.PoreNetwork` carries the pore positions and radii,
the throat radii, and the throat-to-pore connectivity that PoreScene needs to place the
spheres and cylinders. Unlike the :doc:`network topology <network_topology>` example, the
imported radii are kept as they are -- they are exactly the quantity this example colors
by.


4. Scene setup
^^^^^^^^^^^^^^

The scene is created directly from the physical ``extent`` of the network, which sizes it
and calibrates the axes to the real dimensions of the sample (see :doc:`../concepts`):

.. code-block:: python

   # initialize a new scene
   sc = Scene(pn.extent)

.. tip::

   To reuse a saved camera, lighting and axis configuration instead of the defaults, load
   it from a PoreScene JSON file with
   :meth:`Scene.from_json() <porescene.scene.Scene.from_json>`.

Next, the ``radius`` quantity is registered on the scene. A
:class:`~porescene.config.QuantityConfiguration` names the quantity -- the name
:func:`~porescene.worker.make_radius` looks it up by later -- and gives its gradient the
colors to interpolate, here the ``EMBER`` colormap in reverse via
:meth:`Palette.load(...).reversed() <porescene.color.palette.Palette.reversed>`:

.. code-block:: python

   # initialize PNM quantity "radius"
   sc.config_scene.add_quantity(
       QuantityConfiguration(
           "radius",
           Palette.load(Colormap.EMBER).reversed(),
           heading="Diameter [µm]",
           orientation=Orientation.VERTICAL,
           align=CompassDirection.WEST,
           precision=0,
           factor=2e6,  # converts radius in [m] to diameter in [µm]
       )
   )

The remaining arguments shape the colorbar: ``heading`` sets its title, ``orientation``
and ``align`` stand it vertically on the west (left) side, and ``precision`` fixes the
number of decimals on its tick labels. ``factor`` scales only the values printed on the
colorbar, not the geometry: ``2e6`` turns a radius in meters into a diameter in
micrometers (``2`` for radius to diameter, ``1e6`` for meters to micrometers), which is
why the heading reads *Diameter [µm]*.

.. tip::

   Any member of :class:`~porescene.color.palette.Colormap` can be dropped in here. For a
   continuous quantity such as the radius, a perceptually uniform *sequential* colormap
   keeps equal steps in value looking like equal steps in color, and its hue progression
   stays readable across the shaded spheres and cylinders. Reversing it with
   :meth:`~porescene.color.palette.Palette.reversed` simply flips which end of the range
   is which color.

:func:`~porescene.worker.build_structure` then builds the stick-and-ball geometry, one
sphere per pore and one cylinder per throat. Calibrated axes are added around it:

.. code-block:: python

   # add cylinders and spheres to the scene
   worker.build_structure(sc, pn)

   # add axes around the scene
   sc.create_axes()


5. Render by radius
^^^^^^^^^^^^^^^^^^^

:func:`~porescene.worker.make_radius` does the coloring: it fits a smooth gradient to the
combined pore- and throat-radius range, colors the sphere and cylinder layers accordingly,
and renders the scene into ``pth_out``. It draws no colorbar and returns the path of
the bare image:

.. code-block:: python

   # render the scene and color pores and throats according to their radius
   pth_vis = worker.make_radius(pth_out, pn, sc)

The colorbar is a separate step: :func:`~porescene.worker.make_colorbar` works out the
same limits the render was colored on -- from the same
:func:`~porescene.worker.quantity_range` -- and
:func:`~porescene.image.compose_colorbar` joins the two images. Keeping them apart means
the same render can be given a colorbar in a different place, or none at all:

.. code-block:: python

   # render a colorbar on the same scale, and compose the two
   conf = sc.config_scene["radius"]
   pth_cb = worker.make_colorbar(pth_out, pn, sc, "radius")
   pth_img = image.compose_colorbar(pth_vis, pth_cb, conf.align, conf.orientation)

This first composite is the stick-and-ball view shown at the top of the page: every pore
and throat carries its own color from the reversed ``EMBER`` gradient, next to the
matching colorbar and the on-scale axes.


6. Solid and throats only
^^^^^^^^^^^^^^^^^^^^^^^^^

The same scene is now reused for a second view that swaps the pore spheres for the solid
phase, so the throats can be seen running through ^the pore space of the material. The meshed
solid from the :doc:`solid structure <solid>` example is added, the sphere layer is
switched off in the scene configuration, and the ``radius`` gradient is re-pointed at a
different colormap by reassigning its
:attr:`~porescene.config.QuantityConfiguration.colors`:

.. code-block:: python

   # add the solid object exported by the solid example to the scene
   sc.create_solid(pth_data / "solid.ply")

   # disable the pore spheres so only the solid and throats remain
   sc.config_scene.enable_spheres = False

   # change the colormap for radius quantity
   sc.config_scene["radius"].colors = Palette.load(Colormap.SPEED).all()

Because :func:`~porescene.worker.make_radius` shows and colors a layer only when it is
enabled in the scene configuration, disabling the spheres leaves just the throats -- now
colored by the ``SPEED`` gradient -- threaded through the solid. A second call renders
that view:

.. code-block:: python

   # render the scene and color the throats according to their radius
   pth_vis = worker.make_radius(pth_out, pn, sc)

   # the colorbar follows the new colormap, so it is rendered and composed again
   pth_cb = worker.make_colorbar(pth_out, pn, sc, "radius")
   pth_img = image.compose_colorbar(pth_vis, pth_cb, conf.align, conf.orientation)

.. note::

   Every render resets the scene afterwards -- hiding the pore, throat and cluster layers
   and removing the solid. The two renders are named after the
   layers they show (spheres and cylinders for the first, solid and cylinders for the second),
   so neither overwrites the other.

.. figure:: ../_static/image/example/cylinder-radius+solid+axes.png
   :alt: Pore network throats colored by radius, threaded through the solid phase
   :figclass: ps-figure

   The second render: the pore spheres hidden and the solid phase added, leaving the
   cylinders -- still colored by their radius -- running through the material they connect.


Full script
-----------

The complete example, also available on GitHub:
`examples/network_morphology.py <https://github.com/fefafe/porescene/blob/main/examples/network_morphology.py>`_.

.. literalinclude:: ../../../examples/network_morphology.py
   :language: python
   :caption: examples/network_morphology.py
   :linenos:


References
----------

.. footbibliography::
