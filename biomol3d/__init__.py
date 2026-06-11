"""BioMol3D — generate beautiful 3D animations of biomolecules.

Public API:
    from biomol3d import DNAHelix, get_molecule, MOLECULES, THEMES, render_animation
"""

from .dna import DNAHelix, complement, random_sequence
from .molecules import Molecule, get_molecule, MOLECULES
from .styling import THEMES, get_theme, BASE_COLORS, CPK_COLORS
from .render import render_animation, render_still
from .viewer import (
    show_interactive, export_html, export_html_paracetamol,
    build_paracetamol_figure,
)

__all__ = [
    "DNAHelix",
    "complement",
    "random_sequence",
    "Molecule",
    "get_molecule",
    "MOLECULES",
    "THEMES",
    "get_theme",
    "BASE_COLORS",
    "CPK_COLORS",
    "render_animation",
    "render_still",
    "show_interactive",
    "export_html",
    "export_html_paracetamol",
    "build_paracetamol_figure",
]

__version__ = "1.0.0"
