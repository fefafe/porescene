Examples
========

Annotated scripts showing how to build and render scenes with PoreScene, and how to draw
the annotations that go with them.

Every example reads its input from the repository's ``data/`` folder and writes everything
it produces -- meshes, renders, colorbars, videos -- to ``tmp/example/<script name>/``, so
running an example never changes the input data.

Static visualizations
---------------------

.. raw:: html

   <div class="ps-tiles col-2">
     <a class="ps-tile" href="examples/solid.html">
       <img class="ps-tile-image" src="_static/image/example/solid+axes.png" alt="Solid structure of a freeze-dried maltodextrin solution captured with X-ray micro-computer tomographic imaging" loading="lazy">
       <div class="ps-example-caption">
         <h3 class="ps-tile-title">Solid Structure</h3>
         <p class="ps-tile-desc">Render a solid pore structure loaded from a PLY mesh, with a camera, lighting, and axes.</p>
       </div>
     </a>
     <a class="ps-tile" href="examples/segmentation.html">
       <img class="ps-tile-image" src="_static/image/example/cluster-random+axes.png" alt="Segmented pore space with each void cluster colored individually" loading="lazy">
       <div class="ps-example-caption">
         <h3 class="ps-tile-title">Segmentation</h3>
         <p class="ps-tile-desc">Render a segmented pore space, coloring each void cluster with a random color from a colormap.</p>
       </div>
     </a>
     <a class="ps-tile" href="examples/network_topology.html">
       <img class="ps-tile-image" src="_static/image/example/cylinder-green+sphere-orange+axes.png" alt="Pore network in stick-and-ball representation with orange pores and dark-green throats" loading="lazy">
       <div class="ps-example-caption">
         <h3 class="ps-tile-title">Network topology</h3>
         <p class="ps-tile-desc">Build a stick-and-ball pore network scene with all pores colored orange, all throats dark green, and on-scale axes.</p>
       </div>
     </a>
     <a class="ps-tile" href="examples/network_morphology.html">
       <img class="ps-tile-image" src="_static/image/example/cylinder-radius+sphere-radius+axes.png" alt="Pore network structure colored by pore radius" loading="lazy">
       <div class="ps-example-caption">
         <h3 class="ps-tile-title">Network Morphology</h3>
         <p class="ps-tile-desc">Build a pore network scene colored by pore radius, with a solid overlay and axes.</p>
       </div>
     </a>
     <a class="ps-tile" href="examples/network_coordination_number.html">
       <img class="ps-tile-image" src="_static/image/example/sphere-coordination-number+axes.png" alt="Pore network with pores colored by coordination number" loading="lazy">
       <div class="ps-example-caption">
         <h3 class="ps-tile-title">Network coordination number</h3>
         <p class="ps-tile-desc">Build a pore network scene with the pores colored by coordination number using a discrete palette and axes.</p>
       </div>
     </a>
     <a class="ps-tile" href="examples/network_random.html">
       <img class="ps-tile-image" src="_static/image/example/random-qualitative.png" alt="Pore network with every pore and throat colored at random" loading="lazy">
       <div class="ps-example-caption">
         <h3 class="ps-tile-title">Network random coloring</h3>
         <p class="ps-tile-desc">Tell individual pores and throats apart with a random identity coloring, comparing a continuous and a qualitative palette.</p>
       </div>
     </a>
     <a class="ps-tile" href="examples/network_state.html">
       <img class="ps-tile-image" src="_static/image/carousel/example/cylinder-concentration+sphere-concentration+axes+state-700.png" alt="Pore network with pores and throats colored by concentration at one simulation state" loading="lazy">
       <div class="ps-example-caption">
         <h3 class="ps-tile-title">Network states</h3>
         <p class="ps-tile-desc">Render a series of simulation states, coloring the pores and throats by concentration on one fixed color scale.</p>
       </div>
     </a>
     <a class="ps-tile" href="examples/network_openpnm.html">
       <img class="ps-tile-image" src="_static/image/example/figure-openpnm.png" alt="Five renderings of a cubic pore network colored by concentration at increasing times, with a common colorbar" loading="lazy">
       <div class="ps-example-caption">
         <h3 class="ps-tile-title">Network from OpenPNM</h3>
         <p class="ps-tile-desc">Solve a transient diffusion problem with OpenPNM, hand the network and its states over to PoreScene, and compose the renders with a common colorbar into one figure.</p>
       </div>
     </a>
     <a class="ps-tile" href="examples/voronoi_cells.html">
       <img class="ps-tile-image" src="_static/image/example/cell-porosity+axes.png" alt="Voronoi cells of a pore network, colored by their porosity" loading="lazy">
       <div class="ps-example-caption">
         <h3 class="ps-tile-title">Voronoi cells</h3>
         <p class="ps-tile-desc">Render the Voronoi cells around the pores of a network, each colored by its porosity, with rounded edges that set neighboring cells apart.</p>
       </div>
     </a>
   </div>

.. toctree::
   :hidden:

   examples/solid
   examples/segmentation
   examples/network_topology
   examples/network_morphology
   examples/network_coordination_number
   examples/network_random
   examples/network_state
   examples/network_openpnm
   examples/voronoi_cells


Animations
----------

.. raw:: html

   <div class="ps-tiles col-2">
     <a class="ps-tile" href="examples/animation_solid.html">
       <video class="ps-tile-image" autoplay loop muted playsinline preload="metadata"
              poster="_static/image/example/solid+axes.png"
              aria-label="Turntable animation of a solid pore structure orbited by the camera">
         <source src="_static/video/solid+axes.mp4" type="video/mp4">
       </video>
       <div class="ps-example-caption">
         <h3 class="ps-tile-title">Rotating solid structure</h3>
         <p class="ps-tile-desc">Orbit the camera around a solid pore structure, render every step as a frame, and encode the sequence into a seamlessly looping MP4.</p>
       </div>
     </a>
   </div>

.. toctree::
   :hidden:

   examples/animation_solid


Annotations
-----------

.. raw:: html

   <div class="ps-tiles col-2">
     <a class="ps-tile" href="examples/colorbar.html">
       <img class="ps-tile-image" src="_static/image/example/cb-diameter+horizontal.png" alt="Horizontal colorbar from 0 to 40 µm in the batlow colormap" loading="lazy">
       <div class="ps-example-caption">
         <h3 class="ps-tile-title">Standalone colorbar</h3>
         <p class="ps-tile-desc">Draw a colorbar from a range of values alone, without a scene, and save it to SVG and PNG at its own size for composing figures elsewhere.</p>
       </div>
     </a>
     <a class="ps-tile" href="examples/annotation.html">
       <img class="ps-tile-image" src="_static/image/example/figure-drying.png" alt="Drying pore network with its pores colored by state, a title, the simulation step and a legend arranged around it" loading="lazy">
       <div class="ps-example-caption">
         <h3 class="ps-tile-title">Annotated figure</h3>
         <p class="ps-tile-desc">Draw colorbars, a legend, a title and a timestamp, and compose them around the render of a drying pore network into a finished figure.</p>
       </div>
     </a>
   </div>

.. toctree::
   :hidden:

   examples/colorbar
   examples/annotation
