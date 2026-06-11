"""DNA double-helix geometry.

Builds an idealized B-DNA double helix from a nucleotide sequence. Real B-DNA
parameters are used (Angstrom units) so proportions look right:

    rise per base pair   ~ 3.4 Å   (one full turn every 10 bp, ~34 Å)
    helical twist        ~ 36°/bp
    backbone radius      ~ 10 Å    (~20 Å / 2 nm diameter)

The two strands are offset by less than 180° so the chords between them trace
out the characteristic major/minor grooves rather than passing through the axis.
"""

import math
import numpy as np

try:
    from scipy.interpolate import splprep, splev
    _HAS_SCIPY = True
except Exception:  # pragma: no cover - scipy is a soft dependency
    _HAS_SCIPY = False

_COMPLEMENT = {"A": "T", "T": "A", "G": "C", "C": "G", "U": "A", "N": "N"}

# B-DNA structural constants.
RISE_PER_BP = 3.4          # Å along the helical axis
TWIST_PER_BP = math.radians(36.0)
BACKBONE_RADIUS = 10.0     # Å
STRAND_OFFSET = math.radians(150.0)  # angular gap between strands -> grooves


def complement(seq, rna=False):
    """Return the Watson-Crick complement of a DNA/RNA sequence."""
    table = dict(_COMPLEMENT)
    if rna:
        table["A"] = "U"
    return "".join(table.get(b, "N") for b in seq.upper())


def random_sequence(length, seed=None):
    """Generate a random A/T/G/C sequence of the given length."""
    rng = np.random.default_rng(seed)
    return "".join(rng.choice(list("ATGC"), size=int(length)))


def clean_sequence(seq):
    """Uppercase and keep only valid nucleotide letters."""
    seq = "".join(c for c in seq.upper() if c in "ATGCUN")
    if not seq:
        raise ValueError("Sequence contains no valid nucleotides (A/T/G/C/U).")
    return seq


def _smooth(points, samples_per_segment=12):
    """Return a smooth spline through 3D control points.

    Falls back to the raw points (no smoothing) if SciPy is unavailable or the
    sequence is too short to fit a cubic spline.
    """
    points = np.asarray(points, dtype=float)
    n = len(points)
    if not _HAS_SCIPY or n < 4:
        return points
    k = min(3, n - 1)
    # s=0 -> interpolating spline (passes through every backbone point).
    tck, _ = splprep(points.T, s=0, k=k)
    u = np.linspace(0.0, 1.0, max(n * samples_per_segment, n))
    return np.asarray(splev(u, tck)).T


class DNAHelix:
    """An idealized B-DNA double helix built from a sequence.

    Attributes (all centered on the origin after build):
        sequence, complement : strings
        strand_a, strand_b   : (M, 3) smoothed backbone polylines
        rungs                : list of dicts describing each base pair, each with
                               'a', 'b' (3-vectors), 'mid', and base letters.
        bounds               : (lo, hi) 3-vectors of the bounding box.
    """

    def __init__(self, sequence, rna=False,
                 rise=RISE_PER_BP, twist=TWIST_PER_BP,
                 radius=BACKBONE_RADIUS, offset=STRAND_OFFSET):
        self.sequence = clean_sequence(sequence)
        self.rna = rna
        self.complement = complement(self.sequence, rna=rna)
        self.rise = rise
        self.twist = twist
        self.radius = radius
        self.offset = offset
        self._build()

    def _build(self):
        n = len(self.sequence)
        ctrl_a = np.zeros((n, 3))
        ctrl_b = np.zeros((n, 3))
        for i in range(n):
            theta = i * self.twist
            z = i * self.rise
            ctrl_a[i] = (self.radius * math.cos(theta),
                         self.radius * math.sin(theta), z)
            phi = theta + self.offset
            ctrl_b[i] = (self.radius * math.cos(phi),
                         self.radius * math.sin(phi), z)

        # Recenter so the molecule sits at the origin.
        center = np.array([0.0, 0.0, (n - 1) * self.rise / 2.0])
        ctrl_a -= center
        ctrl_b -= center

        self.strand_a = _smooth(ctrl_a)
        self.strand_b = _smooth(ctrl_b)

        # Base-pair rungs: spheres at ~1/3 and ~2/3 along each chord.
        self.rungs = []
        for i in range(n):
            a, b = ctrl_a[i], ctrl_b[i]
            self.rungs.append({
                "a": a,
                "b": b,
                "mid": (a + b) / 2.0,
                "base_a": a + (b - a) * 0.34,   # base on strand A
                "base_b": a + (b - a) * 0.66,   # complementary base
                "letter_a": self.sequence[i],
                "letter_b": self.complement[i],
            })

        allpts = np.vstack([self.strand_a, self.strand_b])
        self.bounds = (allpts.min(axis=0), allpts.max(axis=0))

    def turns(self):
        """Number of full helical turns spanned by the sequence."""
        return len(self.sequence) * math.degrees(self.twist) / 360.0

    def describe(self):
        n = len(self.sequence)
        kind = "RNA" if self.rna else "DNA"
        return (f"{kind} double helix · {n} bp · {self.turns():.1f} turns · "
                f"5'-{self.sequence}-3'")
