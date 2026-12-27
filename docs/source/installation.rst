Installation
============

PoreScene is distributed via `PyPI <https://pypi.org/project/porescene/>`_. The
recommended way to install it is with `uv <https://docs.astral.sh/uv/>`_ -- a
fast, cross-platform (Windows, macOS and Linux) package and project manager that
can also download and manage Python interpreters for you.

.. note::

   The supported Python version is restricted by Blender's `bpy
   <https://docs.blender.org/api/current/index.html>`_ module, which is
   **Python 3.13** at the moment. uv provides this interpreter on demand, so you
   do not need a system-wide Python installation.


Quick setup
-----------

If ``uv`` is already available on your system, create a new directory, open your terminal
and create a new virtual environment with Python 3.13,

.. code-block:: text

   uv venv --python 3.13

and add  ``porescene`` to it:

.. code-block:: text

   uv pip install porescene

If you do not have uv yet, follow the step-by-step setup below.


Step-by-step setup
------------------

1. Install uv
^^^^^^^^^^^^^

Install ``uv`` with the official standalone installer.

On **Windows** (PowerShell):

.. code-block:: text

   powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"

On **macOS** and **Linux**:

.. code-block:: text

   curl -LsSf https://astral.sh/uv/install.sh | sh

Restart your terminal afterwards and verify the installation (all: Windows, macOS, Linux):

.. code-block:: text

   uv --version

.. tip::

   ``uv`` is also available from common package managers, e.g. Homebrew
   (``brew install uv``) or WinGet (``winget install astral-sh.uv``). See the
   `uv installation guide
   <https://docs.astral.sh/uv/getting-started/installation/>`_ for all options.


2. Set up a project
^^^^^^^^^^^^^^^^^^^

Create a new directory an initialize a new virtual environment pinned to Python 3.13.
``uv`` downloads the interpreter if it is not present yet and manages a virtual
environment and dependencies for you:

.. code-block:: text

   uv venv --python 3.13


3. Install PoreScene
^^^^^^^^^^^^^^^^^^^^

Add ``porescene`` to the virtual environment:

.. code-block:: text

   uv pip install porescene

Now, you are ready to create impressive visualizations with PoreScene. See the next chapter for the `basic concepts <concepts.html>`_ of PoreScene, or create your first rendering directly based on of the `example scripts <examples.html>`_.

Hardware requirements
---------------------

PoreScene renders with Blender's *Cycles* engine and runs on any machine Blender
runs on -- Linux, Windows, and macOS, x86-64 and Apple Silicon. There is no
minimum beyond what Blender itself needs; rendering is simply faster with more
resources:

- **GPU (recommended):** an NVIDIA GPU (CUDA or OptiX), AMD GPU (HIP), Intel GPU
  (oneAPI), or Apple Silicon (Metal). The render ``device`` is chosen
  automatically (``"AUTO"``) and falls back to the CPU with a warning where no
  supported GPU is found -- for example, OptiX is not available in macOS builds
  of Blender, where Metal or the CPU is used instead.
- **CPU:** any modern multi-core CPU works. Expect a few seconds per frame at
  512 × 512 px and a handful of samples, minutes at 4096 × 4096 px and 1024
  samples (the publication defaults).
- **Memory:** rendering loads one frame at a time; 8 GB of RAM is plenty for
  single images. Encoding a long video with
  :func:`porescene.image.frames2mp4` is more comfortable with 16 GB or more,
  since frames are processed sequentially.

To check quickly whether a script does what it should, render small and cheap --
set ``"image"`` to e.g. 512 × 512 px and ``"render.samples"`` to ``16`` (or lower)
in the ``porescene.json`` configuration, or lower ``sc.config_image`` and
``sc.config_render.samples`` in Python -- and switch to the publication defaults
only for the final figure.
