"""3D rendering and animation engine for BioMol3D.

Uses Matplotlib's mplot3d. Lines are drawn in several overlapping passes of
decreasing alpha / increasing width to fake a neon "glow/bloom" look, and the
camera orbits the molecule to produce a smooth turntable animation.
"""

import os
import numpy as np
import matplotlib

matplotlib.use("Agg")  # headless: no window, just file output
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter

from .styling import (
    style_axes, get_theme, BASE_COLORS, CPK_COLORS, ELEMENT_RADII,
)


# --- low-level drawing helpers -------------------------------------------

def _glow_line(ax, xs, ys, zs, color, base_width, theme, zorder=2):
    """Draw a polyline with an optional multi-pass glow halo."""
    if theme.get("glow", False):
        layers = theme.get("glow_layers", 5)
        for i in range(layers, 0, -1):
            frac = i / layers
            ax.plot(
                xs, ys, zs,
                color=color,
                linewidth=base_width * (1 + 4.0 * frac),
                alpha=0.06 + 0.05 * (1 - frac),
                solid_capstyle="round",
                zorder=zorder,
            )
    ax.plot(
        xs, ys, zs,
        color=color, linewidth=base_width, alpha=1.0,
        solid_capstyle="round", zorder=zorder + 1,
    )


def _glow_points(ax, pts, colors, sizes, theme, zorder=3):
    """Scatter spheres with a soft halo behind each point."""
    pts = np.asarray(pts)
    if len(pts) == 0:
        return
    if theme.get("glow", False):
        ax.scatter(
            pts[:, 0], pts[:, 1], pts[:, 2],
            s=[s * 3.2 for s in sizes], c=colors,
            alpha=0.12, edgecolors="none", depthshade=True, zorder=zorder,
        )
    ax.scatter(
        pts[:, 0], pts[:, 1], pts[:, 2],
        s=sizes, c=colors, alpha=1.0,
        edgecolors="white", linewidths=0.4,
        depthshade=True, zorder=zorder + 1,
    )


# --- scene builders -------------------------------------------------------

def draw_dna(ax, helix, theme, reveal=1.0):
    """Render a DNAHelix into a 3D axis.

    reveal in [0, 1] controls how much of the molecule is drawn, enabling a
    "build-up" animation where the helix grows from one end.
    """
    n_rungs = len(helix.rungs)
    show = max(1, int(round(reveal * n_rungs)))

    # Backbone fraction matching the revealed rungs.
    frac = show / n_rungs
    a, b = helix.strand_a, helix.strand_b
    na = max(2, int(round(frac * len(a))))
    nb = max(2, int(round(frac * len(b))))

    _glow_line(ax, a[:na, 0], a[:na, 1], a[:na, 2],
               theme["strand_a"], 3.0, theme, zorder=2)
    _glow_line(ax, b[:nb, 0], b[:nb, 1], b[:nb, 2],
               theme["strand_b"], 3.0, theme, zorder=2)

    base_pts, base_cols, base_sizes = [], [], []
    for rung in helix.rungs[:show]:
        ca = BASE_COLORS.get(rung["letter_a"], "#BBBBBB")
        cb = BASE_COLORS.get(rung["letter_b"], "#BBBBBB")
        mid = rung["mid"]
        # Two halves of the rung, colored per base.
        ax.plot(*np.array([rung["a"], mid]).T, color=ca,
                linewidth=2.0, alpha=0.9, zorder=3)
        ax.plot(*np.array([mid, rung["b"]]).T, color=cb,
                linewidth=2.0, alpha=0.9, zorder=3)
        base_pts.extend([rung["base_a"], rung["base_b"]])
        base_cols.extend([ca, cb])
        base_sizes.extend([55, 55])

    _glow_points(ax, base_pts, base_cols, base_sizes, theme, zorder=4)


def draw_molecule(ax, mol, theme, reveal=1.0):
    """Render a small Molecule (ball-and-stick) into a 3D axis."""
    n_atoms = len(mol.elements)
    show = max(1, int(round(reveal * n_atoms)))

    # Bonds (only those whose endpoints are revealed).
    bond_color = "#9AA7C7" if theme["background"][1] in "01234" else "#555B6E"
    for i, j in mol.bonds:
        if i < show and j < show:
            p, q = mol.coords[i], mol.coords[j]
            _glow_line(ax, [p[0], q[0]], [p[1], q[1]], [p[2], q[2]],
                       bond_color, 2.2, theme, zorder=2)

    pts = mol.coords[:show]
    cols = [CPK_COLORS.get(mol.elements[i], "#CCCCCC") for i in range(show)]
    sizes = [320 * ELEMENT_RADII.get(mol.elements[i], 0.8) for i in range(show)]
    _glow_points(ax, pts, cols, sizes, theme, zorder=4)


# --- framing & titling ----------------------------------------------------

def _frame_scene(ax, bounds, pad=1.12):
    """Set equal-aspect limits around a bounding box."""
    lo, hi = np.asarray(bounds[0]), np.asarray(bounds[1])
    center = (lo + hi) / 2.0
    span = float(np.max(hi - lo)) * pad
    span = max(span, 1.0)
    half = span / 2.0
    ax.set_xlim(center[0] - half, center[0] + half)
    ax.set_ylim(center[1] - half, center[1] + half)
    ax.set_zlim(center[2] - half, center[2] + half)
    try:
        ax.set_box_aspect((1, 1, 1))
    except Exception:
        pass


def _add_titles(fig, theme, title, subtitle):
    if title:
        fig.text(0.5, 0.95, title, ha="center", va="top",
                 fontsize=18, fontweight="bold",
                 color=theme["title_color"], family="DejaVu Sans")
    if subtitle:
        fig.text(0.5, 0.045, subtitle, ha="center", va="bottom",
                 fontsize=10.5, color=theme["subtitle_color"],
                 family="DejaVu Sans")


# --- public API -----------------------------------------------------------

def _make_axis(theme):
    fig = plt.figure(figsize=(8, 8), dpi=110)
    ax = fig.add_subplot(111, projection="3d")
    style_axes(ax, theme)
    fig.subplots_adjust(left=0, right=1, bottom=0, top=1)
    return fig, ax

# --- public API -----------------------------------------------------------


def render_still(obj, output, theme="neon", title=None, subtitle=None,
                 elev=12.0, azim=45.0):
    """Render a single still image (PNG) of a DNAHelix or Molecule."""
    theme = get_theme(theme) if isinstance(theme, str) else theme
    fig, ax = _make_axis(theme)
    _draw_any(ax, obj, theme, reveal=1.0)
    _frame_scene(ax, obj.bounds)
    ax.view_init(elev=elev, azim=azim)
    _add_titles(fig, theme, title, subtitle)
    os.makedirs(os.path.dirname(os.path.abspath(output)) or ".", exist_ok=True)
    fig.savefig(output, facecolor=theme["background"])
    plt.close(fig)
    return output


def _draw_any(ax, obj, theme, reveal):
    from .dna import DNAHelix
    from .molecules import Molecule
    if isinstance(obj, DNAHelix):
        draw_dna(ax, obj, theme, reveal=reveal)
    elif isinstance(obj, Molecule):
        draw_molecule(ax, obj, theme, reveal=reveal)
    else:
        raise TypeError(f"Cannot render object of type {type(obj).__name__}")


def render_animation(obj, output, theme="neon", frames=120, fps=30,
                     title=None, subtitle=None, mode="spin",
                     elev=12.0, fmt=None, on_progress=None):
    """Render an orbiting animation of a DNAHelix or Molecule.

    mode:
        "spin"  -> camera orbits the fully-drawn molecule (360°).
        "build" -> molecule grows from one end while the camera orbits.
    fmt: "gif" or "mp4". Inferred from the output extension if None.
    on_progress: optional callable(frame_index, total_frames).
    """
    theme = get_theme(theme) if isinstance(theme, str) else theme
    fmt = (fmt or os.path.splitext(output)[1].lstrip(".") or "gif").lower()

    fig, ax = _make_axis(theme)
    _add_titles(fig, theme, title, subtitle)

    def update(frame):
        ax.cla()
        style_axes(ax, theme)
        azim = (frame / frames) * 360.0
        if mode == "build":
            reveal = min(1.0, 0.12 + 0.88 * (frame / max(1, frames - 1)))
        else:
            reveal = 1.0
        _draw_any(ax, obj, theme, reveal=reveal)
        _frame_scene(ax, obj.bounds)
        ax.view_init(elev=elev, azim=azim)
        if on_progress:
            on_progress(frame + 1, frames)
        return []

    anim = FuncAnimation(fig, update, frames=frames, interval=1000 / fps,
                         blit=False)

    os.makedirs(os.path.dirname(os.path.abspath(output)) or ".", exist_ok=True)
    if fmt == "mp4":
        try:
            from matplotlib.animation import FFMpegWriter
            writer = FFMpegWriter(fps=fps, bitrate=3200,
                                  extra_args=["-pix_fmt", "yuv420p"])
        except Exception as exc:  # pragma: no cover
            raise RuntimeError(
                "MP4 output needs ffmpeg installed and on PATH."
            ) from exc
    else:
        writer = PillowWriter(fps=fps)

    anim.save(output, writer=writer, savefig_kwargs={
        "facecolor": theme["background"]})
    plt.close(fig)
    return output
