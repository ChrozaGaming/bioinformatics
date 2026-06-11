"""Color palettes and visual themes for BioMol3D.

A "theme" is a dict describing the scene look (background, axes, glow).
Per-base and per-element colors live in BASE_COLORS / CPK_COLORS.
"""

# Watson-Crick base colors — vivid, high-contrast on a dark background.
BASE_COLORS = {
    "A": "#FF5E5B",  # adenine  — coral red
    "T": "#FFD93D",  # thymine  — gold
    "G": "#6BCB77",  # guanine  — green
    "C": "#4D96FF",  # cytosine — blue
    "U": "#C780FA",  # uracil   — violet (for RNA)
}

# CPK element colors (standard chemistry convention).
CPK_COLORS = {
    "H": "#FFFFFF",
    "C": "#3A3A3A",
    "N": "#3050F8",
    "O": "#FF2D2D",
    "P": "#FF8000",
    "S": "#FFE100",
    "F": "#90E050",
    "Cl": "#1FF01F",
    "Br": "#A62929",
    "Na": "#AB5CF2",
    "Fe": "#E06633",
}

# Van der Waals-ish radii (relative, used only for marker sizing).
ELEMENT_RADII = {
    "H": 0.55, "C": 0.85, "N": 0.80, "O": 0.78, "P": 1.05,
    "S": 1.05, "F": 0.72, "Cl": 1.00, "Br": 1.10, "Na": 1.20, "Fe": 1.15,
}


THEMES = {
    # Deep-space neon — the flagship look.
    "neon": {
        "background": "#05060E",
        "strand_a": "#00E5FF",   # cyan backbone
        "strand_b": "#FF4FD8",   # magenta backbone
        "glow": True,
        "glow_layers": 6,
        "axis_off": True,
        "grid": False,
        "title_color": "#E8ECF5",
        "subtitle_color": "#7C89A8",
    },
    # Soft scientific look on near-black with subtle glow.
    "midnight": {
        "background": "#0E1320",
        "strand_a": "#8AB4FF",
        "strand_b": "#C0A0FF",
        "glow": True,
        "glow_layers": 4,
        "axis_off": True,
        "grid": False,
        "title_color": "#DCE3F0",
        "subtitle_color": "#6E7C97",
    },
    # Clean light theme for slides / print.
    "paper": {
        "background": "#F7F8FB",
        "strand_a": "#1F77B4",
        "strand_b": "#D62728",
        "glow": False,
        "glow_layers": 0,
        "axis_off": True,
        "grid": False,
        "title_color": "#1A1D24",
        "subtitle_color": "#5A6172",
    },
    # High-energy synthwave.
    "synthwave": {
        "background": "#1A0B2E",
        "strand_a": "#FF6AC1",
        "strand_b": "#27E1C1",
        "glow": True,
        "glow_layers": 7,
        "axis_off": True,
        "grid": False,
        "title_color": "#FDE2FF",
        "subtitle_color": "#A88BC9",
    },
}


def get_theme(name):
    """Return a theme dict by name (case-insensitive). Falls back to 'neon'."""
    key = (name or "neon").lower()
    if key not in THEMES:
        raise ValueError(
            f"Unknown theme '{name}'. Available: {', '.join(sorted(THEMES))}"
        )
    return THEMES[key]


def style_axes(ax, theme):
    """Apply a theme to a Matplotlib 3D axis: hide clutter, set background."""
    bg = theme["background"]
    ax.set_facecolor(bg)
    if ax.figure is not None:
        ax.figure.set_facecolor(bg)

    if theme.get("axis_off", True):
        ax.set_axis_off()

    # Make the 3D panes transparent so only the molecule reads.
    for pane in (ax.xaxis, ax.yaxis, ax.zaxis):
        pane.pane.fill = False
        pane.pane.set_edgecolor((0, 0, 0, 0))
        pane.line.set_color((0, 0, 0, 0))

    if not theme.get("grid", False):
        ax.grid(False)
