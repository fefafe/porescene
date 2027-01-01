PoreScene
=========

PoreScene is a `Blender <https://docs.blender.org/api/current/>`_-based scientific
visualization toolkit for porous media. It renders tomographic images, generated and
reconstructed pore networks, as well as volume tessellations as photorealistic 3D scenes
-- with pores, throats, Voronoi cells, and watershed clusters colored by quantities such
as radius or coordination number using perceptually uniform colormaps, matching
colorbars, and calibrated, on-scale axes.

The advantage: instead of clicking through a 3D editor, you describe the entire scene in a
few lines of Python and render it reproducibly on Blender's GPU-accelerated *Cycles*
engine -- so the same script always yields the same publication-quality figure, ready for
papers, presentations, and animations.

.. carousel::
   :interval: 3500
   :shuffle:
   :credit: Data processing and visualization with PoreScene by Felix Faber. Image licensed under CC-BY-4.0.
   :credit-label: ""
   :source-label: Data source

   .. slide:: /_static/image/carousel/startpage/slide-0.png
      :source: Gruber, S., Faber, F., Vorhauer-Huget, N., & Foerst, P. (2026). Microstructure of a freeze-dried aqueous solution of maltodextrin DE 12 (5 % w/w) [Data set]. Zenodo. https://doi.org/10.5281/zenodo.24122351. Licensed under CC-BY-4.0.

      Microstructure of a freeze-dried sugar solution.

   .. slide:: /_static/image/carousel/startpage/slide-1.png
      :source: Neumann, R., Andreeta, M., & Lucas-Oliveira, E. (2020). 11 Sandstones: Raw, filtered and segmented data [Dataset]. Digital Porous Media Portal. https://doi.org/10.17612/f4h1-w124. Licensed under ODC-By-1.0.

      Pore and throat morphology of a pore network extracted from micro-computed tomography (µ-CT) data.

   .. slide:: /_static/image/carousel/startpage/slide-2.png
      :source: Aamer, E., Faber, F., Bhaskaran, S., Dürr, R., Bettenbrock, K., Kienle, A., & Vorhauer-Huget, N. (2026). Pore Network Model for Study of Biofilm Growth Limitations in Porous Substrata. Transport in Porous Media, 153(1), 12. https://doi.org/10.1007/s11242-025-02261-6.

      Simulated lactate concentration during biofilm growth.

   .. slide:: /_static/image/carousel/startpage/slide-3.png
      :alt: PNM stick and ball representation
      :source: Neumann, R., Andreeta, M., & Lucas-Oliveira, E. (2020). 11 Sandstones: Raw, filtered and segmented data [Dataset]. Digital Porous Media Portal. https://doi.org/10.17612/f4h1-w124. Licensed under ODC-By-1.0.

      Pore space tessellation of a reconstructed X-ray µ-CT image of a rock.

   .. slide:: /_static/image/carousel/startpage/slide-4.png
      :alt: Pore coordination numbers
      :source: Altaf, H., & Vorhauer-Huget, N. (2025). Microstructure of a titanium felt porous transport layer (PTL) [Data set]. Zenodo. https://doi.org/10.5281/zenodo.17780831. Licensed under CC-BY-4.0.

      Microstructure of a graded titanium felt used in PEM water electrolyzers.

   .. slide:: /_static/image/carousel/startpage/slide-5.png
      :source: Own in-house data by Felix Faber (unpublished).

      Oxygen concentration during Fickian diffusion.

   .. slide:: /_static/image/carousel/startpage/slide-7.png
      :source: Own in-house data by Felix Faber (unpublished).

      Pore clusters of a regular pore network.

   .. slide:: /_static/image/carousel/startpage/slide-8.png
      :source: Faber, F., Vorhauer-Huget, N., Thomik, M., Gruber, S., Först, P., & Tsotsas, E. (2025). Pore-scale study of coupled heat and mass transfer during primary freeze-drying using an irregular pore network model. Drying Technology, 43(1–2), 162–182. https://doi.org/10.1080/07373937.2024.2407062.

      Ice saturation in the pore space during freeze-drying.

   .. slide:: /_static/image/carousel/startpage/slide-9.png
      :source: Own in-house data by Lars Beyer (unpublished).

      Structure of an *in-silico* computed biofilm.

   .. slide:: /_static/image/carousel/startpage/slide-11.png
      :source: Own in-house data by Simson Julian Rodrigues (unpublished).

      Packed bed of monodisperse alumina spheres.

   .. slide:: /_static/image/carousel/startpage/slide-12.png
      :source: Koddenberg, T. (2025). Sample micro-CT data of wood accompanying the article “A New Dimension in Wood Anatomy Education: Exploring Softwood and Hardwood Structures in 3D” [Data set]. Zenodo. https://doi.org/10.5281/zenodo.16525101. Licensed under CC-BY-4.0.

      Microstructure of Scots pine (left, softwood), and poplar (right, hardwood).

   .. slide:: /_static/image/carousel/startpage/slide-13.png
      :source: Kuhlmann, K. (2022). Repository for “From µCT-Data to CFD: An Open Source Workflow for Engineering Applications.” https://doi.org/10.5281/zenodo.6521710. Licensed under CC-BY-4.0.

      Open-cell foam (10 ppi).

   .. slide:: /_static/image/carousel/startpage/slide-14.png
      :source: Hapca, S., Baveye, P., Wilson, C., Lark, R. M., & Otten, W. (2015). X-ray CT soil data [Data set]. figshare. https://doi.org/10.6084/m9.figshare.1494710.v1. Licensed under CC-BY-4.0.

      Soil matrix (left) and pore space (right) from X-ray computed tomography at a voxel size of 15.8 µm, both shown with dense mineral particles.

   .. slide:: /_static/image/carousel/startpage/slide-15.png
      :source: Tang, K. (2024). 3D micro/nano-CT datasets of sandstone rock, lithium-ion battery, and fuel cell used for testing P3T-Net [Data set]. Zenodo. https://doi.org/10.5281/zenodo.12633623. Licensed under CC-BY-4.0.

      Solid phase of a Li-ion battery cathode at 128 nm resolution.

   .. slide:: /_static/image/carousel/startpage/slide-17.png
      :source: Richter, Z. (2025). Pebble Coordinate Map for Generic Pebble-Bed HTGR [Data set]. Zenodo. https://doi.org/10.5281/zenodo.13987973. Licensed under CC-BY-4.0.

      DEM pebble bed colored by contact coordination number (computed from the full dataset).

   .. slide:: /_static/image/carousel/startpage/slide-18.png
      :source: Kutscherauer, M., Scott, A., Böcklein, S., Mestl, G., Turek, T., & Wehinger, G. D. (2023). Supplemental material: A conjugated heat and mass transfer model to implement reaction in particle-resolved CFD simulations of catalytic fixed bed reactors. https://doi.org/10.5281/zenodo.8196558. Licensed under CC-BY-4.0.

      Orientation of ring-shaped catalyst particles in a tubular packed-bed reactor.


Navigation
----------

.. raw:: html

   <div class="ps-tiles">
     <a class="ps-tile clickable" href="installation.html">
       <svg class="ps-tile-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
         <path d="M12 3v12"/>
         <path d="m7 10 5 5 5-5"/>
         <path d="M4 19h16"/>
       </svg>
       <h3 class="ps-tile-title">Installation</h3>
       <p class="ps-tile-desc">Set up PoreScene and its Blender-based rendering pipeline.</p>
     </a>
     <a class="ps-tile clickable" href="concepts.html">
       <svg class="ps-tile-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
         <circle cx="12" cy="12" r="10"/>
         <polygon points="16.24 7.76 14.12 14.12 7.76 16.24 9.88 9.88 16.24 7.76"/>
       </svg>
       <h3 class="ps-tile-title">Concepts</h3>
       <p class="ps-tile-desc">Coordinate axes, units, and how scenes are composed from components.</p>
     </a>
     <a class="ps-tile clickable" href="examples.html">
       <svg class="ps-tile-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
         <rect x="3" y="4" width="18" height="14" rx="2"/>
         <circle cx="8.5" cy="9.5" r="1.5"/>
         <path d="m4 16 4.5-4.5a2 2 0 0 1 2.8 0L17 17"/>
       </svg>
       <h3 class="ps-tile-title">Examples</h3>
       <p class="ps-tile-desc">Annotated scripts showing how to build and render scenes.</p>
     </a>
     <a class="ps-tile clickable" href="api/porescene.html">
       <svg class="ps-tile-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
         <path d="m8 6-5 6 5 6"/>
         <path d="m16 6 5 6-5 6"/>
       </svg>
       <h3 class="ps-tile-title">API Reference</h3>
       <p class="ps-tile-desc">Browse the full module, class, and function documentation.</p>
     </a>
     <a class="ps-tile clickable" href="publications.html">
       <svg class="ps-tile-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
         <path d="M12 7v14"/>
         <path d="M3 18a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1h5a4 4 0 0 1 4 4 4 4 0 0 1 4-4h5a1 1 0 0 1 1 1v13a1 1 0 0 1-1 1h-6a3 3 0 0 0-3 3 3 3 0 0 0-3-3z"/>
       </svg>
       <h3 class="ps-tile-title">Publications</h3>
       <p class="ps-tile-desc">Papers featuring visualizations created with PoreScene.</p>
     </a>
     <a class="ps-tile clickable" href="https://github.com/fefafe/porescene" target="_blank" rel="noopener noreferrer">
       <svg class="ps-tile-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
         <line x1="6" y1="3" x2="6" y2="15"/>
         <circle cx="18" cy="6" r="3"/>
         <circle cx="6" cy="18" r="3"/>
         <path d="M18 9a9 9 0 0 1-9 9"/>
       </svg>
       <h3 class="ps-tile-title">Repository</h3>
       <p class="ps-tile-desc">Browse the source, report issues, and contribute on GitHub.</p>
     </a>
   </div>

.. toctree::
   :maxdepth: 2
   :caption: Getting Started
   :hidden:

   installation
   concepts
   config
   examples

.. toctree::
   :maxdepth: 2
   :caption: API Reference
   :hidden:

   api/porescene

.. toctree::
   :maxdepth: 2
   :caption: Publications
   :hidden:

   publications

Citation
--------

If you use PoreScene to generate figures for a publication, please cite it. Citation
metadata is provided in the repository's ``CITATION.cff``, and the software is archived on
Zenodo under a version-independent concept
`DOI <https://doi.org/10.5281/zenodo.21494378>`_ that always resolves to the latest
release. You can use the BibTeX entry below:

.. code-block:: bibtex

   @software{porescene,
     author = {Faber, Felix and Vorhauer-Huget, Nicole},
     title  = {{PoreScene}},
     year   = {2026},
     doi    = {10.5281/zenodo.21494378},
     url    = {https://github.com/fefafe/porescene},
   }

Creators
--------

.. raw:: html

   <div class="ps-tiles">
     <div class="ps-tile non-clickable">
       <p class="ps-tile-title">Felix Faber</p>
       <p class="ps-tile-subtitle">Creator &amp; maintainer of PoreScene</p>
       <p class="ps-tile-desc">
       <a class="ps-author-orcid" href="https://orcid.org/0009-0004-4860-9269" target="_blank" rel="noopener noreferrer">
         <svg viewBox="0 0 256 256" xmlns="http://www.w3.org/2000/svg" aria-hidden="true" class="inline-icon">
           <path fill="#A6CE39" d="M256,128c0,70.7-57.3,128-128,128C57.3,256,0,198.7,0,128C0,57.3,57.3,0,128,0C198.7,0,256,57.3,256,128z"/>
           <path fill="#FFFFFF" d="M86.3,186.2H70.9V79.1h15.4v48.4V186.2z"/>
           <path fill="#FFFFFF" d="M108.9,79.1h41.6c39.6,0,57,28.3,57,53.6c0,27.5-21.5,53.6-56.8,53.6h-41.8V79.1z M124.3,172.4h24.5c34.9,0,42.9-26.5,42.9-39.7c0-21.5-13.7-39.7-43.7-39.7h-23.7V172.4z"/>
           <path fill="#FFFFFF" d="M88.7,56.8c0,5.5-4.5,10.1-10.1,10.1c-5.6,0-10.1-4.6-10.1-10.1c0-5.6,4.5-10.1,10.1-10.1C84.2,46.7,88.7,51.3,88.7,56.8z"/>
         </svg>
         <span>0009-0004-4860-9269</span>
       </a></p>
       <p class="ps-tile-desc">
       <a class="ps-author-email" href="mailto:felix.faber@ovgu.de">
         <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" class="inline-icon">
           <rect x="3" y="5" width="18" height="14" rx="2"/>
           <path d="m3 7 9 6 9-6"/>
         </svg>
         <span>felix.faber@ovgu.de</span>
       </a></p>
     </div>

     <div class="ps-tile non-clickable">
       <p class="ps-tile-title">Nicole Vorhauer-Huget</p>
       <p class="ps-tile-subtitle">Research group leader <a href="https://tvt.ovgu.de/tpm" target="_blank" rel="noopener noreferrer">Transport in Porous Media</a> at <a href="https://ovgu.de/" target="_blank" rel="noopener noreferrer">OVGU</a></p>
       <p class="ps-tile-desc">
        <a class="ps-author-orcid" href="https://orcid.org/0000-0001-5825-4984" target="_blank" rel="noopener noreferrer">
          <svg viewBox="0 0 256 256" xmlns="http://www.w3.org/2000/svg" aria-hidden="true" class="inline-icon">
            <path fill="#A6CE39" d="M256,128c0,70.7-57.3,128-128,128C57.3,256,0,198.7,0,128C0,57.3,57.3,0,128,0C198.7,0,256,57.3,256,128z"/>
            <path fill="#FFFFFF" d="M86.3,186.2H70.9V79.1h15.4v48.4V186.2z"/>
            <path fill="#FFFFFF" d="M108.9,79.1h41.6c39.6,0,57,28.3,57,53.6c0,27.5-21.5,53.6-56.8,53.6h-41.8V79.1z M124.3,172.4h24.5c34.9,0,42.9-26.5,42.9-39.7c0-21.5-13.7-39.7-43.7-39.7h-23.7V172.4z"/>
            <path fill="#FFFFFF" d="M88.7,56.8c0,5.5-4.5,10.1-10.1,10.1c-5.6,0-10.1-4.6-10.1-10.1c0-5.6,4.5-10.1,10.1-10.1C84.2,46.7,88.7,51.3,88.7,56.8z"/>
          </svg>
          <span>0000-0001-5825-4984</span>
        </a>
       </p>
       <p class="ps-tile-desc">
       <a class="ps-author-email" href="mailto:nicole.vorhauer-huget@ovgu.de">
         <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" class="inline-icon">
           <rect x="3" y="5" width="18" height="14" rx="2"/>
           <path d="m3 7 9 6 9-6"/>
         </svg>
         <span>nicole.vorhauer-huget@ovgu.de</span>
       </a></a>
     </div>
   </div>


Funding
-------

.. raw:: html

   <div class="ps-tiles">
     <div class="ps-tile non-clickable">
       <p class="ps-tile-title">CRC 287 Bulk-Reaction</p>
       <p class="ps-tile-subtitle">This work was funded by the Deutsche Forschungsgemeinschaft (DFG, German Research Foundation) – Project-ID 422037413 – <a href="https://bulk-reaction.de/" target="_blank" rel="noopener noreferrer">TRR 287 Bulk-Reaction</a>.</p>
     </div>
   </div>
