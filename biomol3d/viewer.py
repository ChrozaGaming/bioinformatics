"""Interactive 3D viewers for BioMol3D.

Two ways to explore a molecule by dragging it around:

  * `show_interactive()` opens a native Matplotlib window. Left-drag rotates,
    scroll/right-drag zooms. Works with no extra dependencies.
  * `export_html()` writes a self-contained Plotly HTML file that opens in any
    browser with smooth rotate / zoom / pan. Requires `plotly` to be installed.
"""

import os
import numpy as np
import matplotlib.pyplot as plt

from .styling import get_theme, style_axes, BASE_COLORS, CPK_COLORS, ELEMENT_RADII
from .render import _draw_any, _frame_scene, _add_titles

# Tried in order until one initializes (macOS ships the first).
_INTERACTIVE_BACKENDS = ["macosx", "qtagg", "tkagg", "qt5agg"]


def _build_scene(theme, obj, title, subtitle, elev, azim):
    """Construct a styled 3D figure with the molecule drawn once."""
    fig = plt.figure(figsize=(8, 8))
    ax = fig.add_subplot(111, projection="3d")
    style_axes(ax, theme)
    fig.subplots_adjust(left=0, right=1, bottom=0, top=1)
    _draw_any(ax, obj, theme, reveal=1.0)
    _frame_scene(ax, obj.bounds)
    ax.view_init(elev=elev, azim=azim)
    _add_titles(fig, theme, title, subtitle)
    return fig, ax


def show_interactive(obj, theme="neon", title=None, subtitle=None,
                     elev=12.0, azim=45.0):
    """Open a draggable Matplotlib 3D window (blocks until closed)."""
    theme = get_theme(theme) if isinstance(theme, str) else theme

    last_err = None
    for backend in _INTERACTIVE_BACKENDS:
        try:
            plt.switch_backend(backend)
            break
        except Exception as exc:  # backend not available on this machine
            last_err = exc
    else:
        raise RuntimeError(
            "No interactive Matplotlib backend available "
            f"(tried {', '.join(_INTERACTIVE_BACKENDS)}). Last error: {last_err}"
        )

    fig, _ = _build_scene(theme, obj, title, subtitle, elev, azim)
    fig.canvas.manager.set_window_title("BioMol3D — drag to rotate")
    print("  ↳ drag to rotate · scroll to zoom · close the window to exit")
    plt.show()


# --- Plotly HTML export ---------------------------------------------------

def _plotly_available():
    try:
        import plotly.graph_objects  # noqa: F401
        return True
    except Exception:
        return False


# --- True 3D geometry: real spheres ("bola") + cylinder sticks -------------
# Scatter3d markers are flat billboards that always face the camera, so they
# never look like solid balls. To get shaded 3D balls we build an actual
# triangulated sphere per atom (alphahull=0 → convex hull of a point cloud)
# and a cylinder per bond, then let Plotly's mesh lighting shade them.

# Ball radius (Angstrom) per element for the ball-and-stick look. Smaller than
# real van der Waals radii so bonds stay visible between the balls.
BALL_RADII = {
    "H": 0.32, "C": 0.46, "N": 0.45, "O": 0.44, "P": 0.55,
    "S": 0.55, "F": 0.40, "Cl": 0.52, "Br": 0.58, "Na": 0.62, "Fe": 0.60,
}

# Glossy lighting so each ball reads as a shaded 3D sphere.
_BALL_LIGHTING = dict(ambient=0.45, diffuse=0.85, specular=0.55,
                      roughness=0.35, fresnel=0.15)
_LIGHT_POSITION = dict(x=120, y=200, z=300)


def _sphere_mesh(go, center, radius, color, n=20, hover=None):
    """A shaded 3D ball at `center` with the given radius and CPK color."""
    u = np.linspace(0, 2 * np.pi, n)
    v = np.linspace(0, np.pi, n)
    uu, vv = np.meshgrid(u, v)
    x = center[0] + radius * np.cos(uu) * np.sin(vv)
    y = center[1] + radius * np.sin(uu) * np.sin(vv)
    z = center[2] + radius * np.cos(vv)
    return go.Mesh3d(
        x=x.ravel(), y=y.ravel(), z=z.ravel(),
        alphahull=0, color=color, opacity=1.0, flatshading=False,
        lighting=_BALL_LIGHTING, lightposition=_LIGHT_POSITION,
        hovertext=hover, hoverinfo="text" if hover else "skip",
        showlegend=False, name="",
    )


def _cylinder_mesh(go, p, q, radius, color, n=16):
    """A solid cylinder (bond stick) from point p to point q."""
    p = np.asarray(p, dtype=float)
    q = np.asarray(q, dtype=float)
    axis = q - p
    length = float(np.linalg.norm(axis))
    if length < 1e-9:
        return None
    axis /= length
    # Two basis vectors perpendicular to the bond axis.
    ref = np.array([1.0, 0.0, 0.0]) if abs(axis[0]) < 0.9 else np.array([0.0, 1.0, 0.0])
    n1 = np.cross(axis, ref)
    n1 /= np.linalg.norm(n1)
    n2 = np.cross(axis, n1)
    theta = np.linspace(0, 2 * np.pi, n, endpoint=False)
    ring = (radius * np.cos(theta)[:, None] * n1
            + radius * np.sin(theta)[:, None] * n2)
    pts = np.vstack([p + ring, q + ring])  # two rings → convex hull is a cylinder
    return go.Mesh3d(
        x=pts[:, 0], y=pts[:, 1], z=pts[:, 2],
        alphahull=0, color=color, opacity=1.0, flatshading=False,
        lighting=_BALL_LIGHTING, lightposition=_LIGHT_POSITION,
        hoverinfo="skip", showlegend=False, name="",
    )


def _ball_and_stick_traces(go, mol, stick_radius=0.13, ball_scale=1.0,
                           element_names=None, palette=None,
                           stick_color=None, show_hover=True):
    """Real 3D ball-and-stick traces: cylinder sticks + sphere balls.

    Each bond is split at its midpoint into two half-cylinders colored by the
    two atoms it connects (standard CPK two-tone sticks).

    palette     — optional {element: color} overriding CPK_COLORS (e.g. a pink
                  scheme). stick_color — if set, every stick uses this single
                  color instead of the two-tone atom colors. show_hover — emit
                  per-atom hover labels (set False for a clean, text-free view).
    """
    element_names = element_names or {}
    palette = palette or {}

    def atom_color(elem):
        return palette.get(elem) or CPK_COLORS.get(elem, "#CCCCCC")

    traces = []

    # Sticks: two half-cylinders per bond, colored by each endpoint's element.
    for i, j in mol.bonds:
        p, q = mol.coords[i], mol.coords[j]
        mid = (p + q) / 2.0
        ci = stick_color or atom_color(mol.elements[i])
        cj = stick_color or atom_color(mol.elements[j])
        for a, b, c in ((p, mid, ci), (mid, q, cj)):
            cyl = _cylinder_mesh(go, a, b, stick_radius, c)
            if cyl is not None:
                traces.append(cyl)

    # Balls: one shaded sphere per atom. Hover/tap shows just the atom's name.
    for idx, elem in enumerate(mol.elements):
        radius = ball_scale * BALL_RADII.get(elem, 0.45)
        hover = element_names.get(elem, elem) if show_hover else None
        traces.append(_sphere_mesh(go, mol.coords[idx], radius,
                                   atom_color(elem), hover=hover))
    return traces


def _dna_traces(go, helix, theme):
    traces = []
    a, b = helix.strand_a, helix.strand_b
    traces.append(go.Scatter3d(
        x=a[:, 0], y=a[:, 1], z=a[:, 2], mode="lines",
        line=dict(color=theme["strand_a"], width=8),
        name="strand A", hoverinfo="skip"))
    traces.append(go.Scatter3d(
        x=b[:, 0], y=b[:, 1], z=b[:, 2], mode="lines",
        line=dict(color=theme["strand_b"], width=8),
        name="strand B", hoverinfo="skip"))

    # Rungs: one line trace per base pair (colored by base).
    for rung in helix.rungs:
        ca = BASE_COLORS.get(rung["letter_a"], "#BBBBBB")
        mid = rung["mid"]
        seg_a = np.array([rung["a"], mid])
        seg_b = np.array([mid, rung["b"]])
        cb = BASE_COLORS.get(rung["letter_b"], "#BBBBBB")
        traces.append(go.Scatter3d(
            x=seg_a[:, 0], y=seg_a[:, 1], z=seg_a[:, 2], mode="lines",
            line=dict(color=ca, width=5), showlegend=False, hoverinfo="skip"))
        traces.append(go.Scatter3d(
            x=seg_b[:, 0], y=seg_b[:, 1], z=seg_b[:, 2], mode="lines",
            line=dict(color=cb, width=5), showlegend=False, hoverinfo="skip"))

    # Base spheres in two passes (A bases / B bases) for hover labels.
    bases = [(r["base_a"], BASE_COLORS.get(r["letter_a"], "#BBB"), r["letter_a"])
             for r in helix.rungs]
    bases += [(r["base_b"], BASE_COLORS.get(r["letter_b"], "#BBB"), r["letter_b"])
              for r in helix.rungs]
    pts = np.array([p for p, _, _ in bases])
    traces.append(go.Scatter3d(
        x=pts[:, 0], y=pts[:, 1], z=pts[:, 2], mode="markers",
        marker=dict(size=7, color=[c for _, c, _ in bases],
                    line=dict(color="white", width=0.5)),
        text=[lbl for _, _, lbl in bases], hovertemplate="%{text}<extra></extra>",
        showlegend=False))
    return traces


def _molecule_traces(go, mol, theme):
    # Real 3D balls (shaded spheres) + cylinder sticks.
    element_names = {"H": "Hydrogen", "C": "Carbon", "N": "Nitrogen",
                     "O": "Oxygen", "S": "Sulfur", "P": "Phosphorus"}
    return _ball_and_stick_traces(go, mol, stick_radius=0.12, ball_scale=1.0,
                                  element_names=element_names)


# Pink color scheme for the paracetamol balls/sticks. Shades of pink so the
# molecule still reads as a structure while being unmistakably pink.
PARACETAMOL_PINK = {
    "C": "#ff4fa3",   # carbon  — hot pink
    "O": "#ff7eb6",   # oxygen  — soft pink
    "N": "#d65db1",   # nitrogen— magenta-pink
    "H": "#ffd6ec",   # hydrogen— pale pink
}


# Indonesian element names shown when a ball is pressed/hovered.
_ATOM_NAMES_ID = {
    "C": "Karbon (C)",
    "O": "Oksigen (O)",
    "N": "Nitrogen (N)",
    "H": "Hidrogen (H)",
}


def build_paracetamol_figure():
    """Return the Plotly figure for paracetamol: pink 3D balls + sticks.

    Shaded pink spheres + sticks on a dark background, "Paracetamol" as the only
    fixed text, and per-atom names on press/hover. Use ``.show()`` to display it
    inline (e.g. in a Jupyter notebook) or ``export_html_paracetamol`` to write
    a standalone HTML file.
    """
    if not _plotly_available():
        raise RuntimeError(
            "Plotly is not installed. Install it with:  pip install plotly"
        )
    import plotly.graph_objects as go
    from .molecules import get_molecule

    mol = get_molecule("paracetamol")

    background = "#1a0a1a"     # deep purple-black
    title_color = "#ff69b4"    # hot pink

    # Real 3D pink balls + pink sticks. Pressing a ball shows the atom's name.
    traces = _ball_and_stick_traces(
        go, mol, stick_radius=0.13, ball_scale=1.15,
        palette=PARACETAMOL_PINK, stick_color="#ff8fc7",
        element_names=_ATOM_NAMES_ID, show_hover=True,
    )

    # Scene framing — tight padding + a close camera so the molecule fills the
    # frame the way it does in the reference image.
    lo, hi = np.asarray(mol.bounds[0]), np.asarray(mol.bounds[1])
    span = float(np.max(hi - lo)) * 1.02
    center = (lo + hi) / 2.0
    rng = [center - span / 2, center + span / 2]

    axis_style = dict(
        showbackground=False, showgrid=False, zeroline=False,
        showticklabels=False, title="", visible=False
    )

    fig = go.Figure(data=traces)
    fig.update_layout(
        paper_bgcolor=background,
        plot_bgcolor=background,
        title=dict(text="Paracetamol", x=0.5, xanchor="center",
                   y=0.97, yanchor="top",
                   font=dict(color=title_color, size=30,
                             family="Arial, sans-serif")),
        margin=dict(l=0, r=0, t=70, b=0),
        scene=dict(
            bgcolor=background,
            xaxis=dict(axis_style, range=[rng[0][0], rng[1][0]]),
            yaxis=dict(axis_style, range=[rng[0][1], rng[1][1]]),
            zaxis=dict(axis_style, range=[rng[0][2], rng[1][2]]),
            aspectmode="cube",
            camera=dict(eye=dict(x=1.25, y=1.15, z=0.7)),
        ),
        showlegend=False,
        # Pink-themed name label that pops up when a ball is pressed/hovered.
        hoverlabel=dict(bgcolor="#2a0f2a", bordercolor="#ff1493",
                        font=dict(color="#ffd6ec", size=15,
                                  family="Arial, sans-serif")),
    )
    return fig


def export_html_paracetamol(output="paracetamol.html", auto_open=True):
    """Write the paracetamol viewer (pink 3D balls, atom names) to an HTML file.

    Minimal page: just the molecule and the title "Paracetamol"; pressing a ball
    shows that atom's name. No info panels or toolbar.
    """
    fig = build_paracetamol_figure()
    output = os.path.abspath(output)
    os.makedirs(os.path.dirname(output) or ".", exist_ok=True)
    fig.write_html(output, include_plotlyjs=True, auto_open=auto_open,
                   config={"displayModeBar": False})
    return output


def export_html(obj, output, theme="neon", title=None, subtitle=None,
                auto_open=False):
    """Write a self-contained, draggable Plotly HTML file. Needs `plotly`."""
    if not _plotly_available():
        raise RuntimeError(
            "Plotly is not installed. Install it with:  pip install plotly\n"
            "(then the browser viewer becomes available)."
        )
    import plotly.graph_objects as go
    from .dna import DNAHelix
    from .molecules import Molecule

    theme = get_theme(theme) if isinstance(theme, str) else theme
    if isinstance(obj, DNAHelix):
        traces = _dna_traces(go, obj, theme)
    elif isinstance(obj, Molecule):
        traces = _molecule_traces(go, obj, theme)
    else:
        raise TypeError(f"Cannot render object of type {type(obj).__name__}")

    bg = theme["background"]
    lo, hi = np.asarray(obj.bounds[0]), np.asarray(obj.bounds[1])
    span = float(np.max(hi - lo)) * 1.1 or 1.0
    center = (lo + hi) / 2.0
    rng = [center - span / 2, center + span / 2]
    axis = dict(showbackground=False, showgrid=False, zeroline=False,
                showticklabels=False, title="", visible=False)

    heading = title or ""
    if subtitle:
        heading = f"{heading}<br><sub>{subtitle}</sub>" if heading else subtitle

    fig = go.Figure(data=traces)
    fig.update_layout(
        paper_bgcolor=bg, plot_bgcolor=bg,
        title=dict(text=heading, x=0.5, xanchor="center",
                   font=dict(color=theme["title_color"], size=20)),
        margin=dict(l=0, r=0, t=70, b=0),
        scene=dict(
            bgcolor=bg,
            xaxis=dict(axis, range=[rng[0][0], rng[1][0]]),
            yaxis=dict(axis, range=[rng[0][1], rng[1][1]]),
            zaxis=dict(axis, range=[rng[0][2], rng[1][2]]),
            aspectmode="cube",
            camera=dict(eye=dict(x=1.6, y=1.6, z=0.9)),
        ),
        showlegend=False,
    )
    os.makedirs(os.path.dirname(os.path.abspath(output)) or ".", exist_ok=True)
    fig.write_html(output, include_plotlyjs=True, auto_open=auto_open)
    return output
