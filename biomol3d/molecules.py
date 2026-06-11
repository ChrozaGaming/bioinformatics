"""A small library of molecules for ball-and-stick 3D rendering.

Each molecule is a list of atoms (element + xyz in Angstrom) plus a bond list
(pairs of atom indices). Coordinates are approximate but geometrically sensible
so the shapes read correctly when spun in 3D.
"""

from dataclasses import dataclass
import numpy as np


@dataclass
class Molecule:
    name: str
    elements: list      # list[str]
    coords: np.ndarray  # (N, 3) float array
    bonds: list         # list[(i, j)]

    def __post_init__(self):
        self.coords = np.asarray(self.coords, dtype=float)
        # Center on centroid so rotation looks balanced.
        self.coords -= self.coords.mean(axis=0)

    @property
    def bounds(self):
        return self.coords.min(axis=0), self.coords.max(axis=0)

    def describe(self):
        return f"{self.name} · {len(self.elements)} atoms · {len(self.bonds)} bonds"


def _mol(name, atoms, bonds):
    elements = [a[0] for a in atoms]
    coords = np.array([a[1:] for a in atoms], dtype=float)
    return Molecule(name=name, elements=elements, coords=coords, bonds=bonds)


# --- Molecule definitions -------------------------------------------------
# Atom tuples are (Element, x, y, z). Bonds index into the atom list.

def _water():
    return _mol("Water (H₂O)", [
        ("O", 0.000, 0.000, 0.000),
        ("H", 0.758, 0.586, 0.000),
        ("H", -0.758, 0.586, 0.000),
    ], [(0, 1), (0, 2)])


def _methane():
    d = 0.629
    return _mol("Methane (CH₄)", [
        ("C", 0, 0, 0),
        ("H", d, d, d),
        ("H", -d, -d, d),
        ("H", -d, d, -d),
        ("H", d, -d, -d),
    ], [(0, 1), (0, 2), (0, 3), (0, 4)])


def _ammonia():
    return _mol("Ammonia (NH₃)", [
        ("N", 0.000, 0.000, 0.000),
        ("H", 0.940, 0.000, -0.330),
        ("H", -0.470, 0.814, -0.330),
        ("H", -0.470, -0.814, -0.330),
    ], [(0, 1), (0, 2), (0, 3)])


def _benzene():
    import math
    atoms, bonds = [], []
    rc, rh = 1.39, 2.46
    for i in range(6):
        a = math.radians(60 * i)
        atoms.append(("C", rc * math.cos(a), rc * math.sin(a), 0.0))
    for i in range(6):
        a = math.radians(60 * i)
        atoms.append(("H", rh * math.cos(a), rh * math.sin(a), 0.0))
    for i in range(6):
        bonds.append((i, (i + 1) % 6))   # ring
        bonds.append((i, i + 6))         # C-H
    return _mol("Benzene (C₆H₆)", atoms, bonds)


def _ethanol():
    return _mol("Ethanol (C₂H₆O)", [
        ("C", -1.16, 0.20, 0.00),
        ("C", 0.05, -0.66, 0.00),
        ("O", 1.20, 0.16, 0.00),
        ("H", -2.07, -0.40, 0.00),
        ("H", -1.18, 0.84, 0.89),
        ("H", -1.18, 0.84, -0.89),
        ("H", 0.07, -1.31, 0.88),
        ("H", 0.07, -1.31, -0.88),
        ("H", 1.96, -0.42, 0.00),
    ], [(0, 1), (1, 2), (0, 3), (0, 4), (0, 5), (1, 6), (1, 7), (2, 8)])


def _paracetamol():
    # Paracetamol (acetaminophen / N-(4-hydroxyphenyl)acetamide), C8H9NO2.
    # Real 3D conformer geometry generated with RDKit (ETKDGv3 embedding +
    # MMFF optimization, seed 42) so the molecule has realistic bond angles
    # and the acetamide group twists out of the ring plane — matching how
    # paracetamol actually looks in 3D viewers (ChemDraw / PubChem).
    # Atom order follows SMILES  CC(=O)Nc1ccc(O)cc1 :
    #   0 methyl C · 1 carbonyl C · 2 carbonyl O · 3 amide N · 4-10 ring C
    #   (7 bears -OH, 8 hydroxyl O) · 11-13 methyl H · 14 N-H · 15,16,18,19
    #   aromatic H · 17 hydroxyl H.
    atoms = [
        ("C",   3.711,   0.019,   0.223),  # 0  methyl carbon
        ("C",   2.362,   0.403,  -0.333),  # 1  carbonyl carbon
        ("O",   2.273,   1.197,  -1.262),  # 2  carbonyl oxygen (C=O)
        ("N",   1.325,  -0.214,   0.342),  # 3  amide nitrogen
        ("C",  -0.058,  -0.085,   0.095),  # 4  ring C (ipso to N)
        ("C",  -0.600,   0.710,  -0.917),  # 5  ring C
        ("C",  -1.986,   0.782,  -1.095),  # 6  ring C
        ("C",  -2.830,   0.060,  -0.262),  # 7  ring C (bears -OH)
        ("O",  -4.173,   0.161,  -0.473),  # 8  hydroxyl oxygen
        ("C",  -2.312,  -0.737,   0.751),  # 9  ring C
        ("C",  -0.926,  -0.808,   0.926),  # 10 ring C
        ("H",   3.730,  -1.037,   0.508),  # 11 methyl H
        ("H",   4.478,   0.177,  -0.541),  # 12 methyl H
        ("H",   3.933,   0.640,   1.095),  # 13 methyl H
        ("H",   1.581,  -0.824,   1.107),  # 14 amide N-H
        ("H",   0.025,   1.289,  -1.589),  # 15 aromatic H
        ("H",  -2.400,   1.403,  -1.884),  # 16 aromatic H
        ("H",  -4.634,  -0.392,   0.178),  # 17 hydroxyl O-H
        ("H",  -2.962,  -1.306,   1.407),  # 18 aromatic H
        ("H",  -0.537,  -1.436,   1.723),  # 19 aromatic H
    ]
    bonds = [
        (0, 1), (1, 2), (1, 3), (3, 4), (4, 5), (5, 6),
        (6, 7), (7, 8), (7, 9), (9, 10), (10, 4), (0, 11),
        (0, 12), (0, 13), (3, 14), (5, 15), (6, 16), (8, 17),
        (9, 18), (10, 19),
    ]
    return _mol("Paracetamol (C₈H₉NO₂)", atoms, bonds)


def _caffeine():
    # Approximate planar coordinates of the caffeine fused-ring system.
    atoms = [
        ("N", -2.00, 1.10, 0.0),   # 0
        ("C", -0.75, 1.55, 0.0),   # 1
        ("N", 0.30, 0.70, 0.0),    # 2
        ("C", -0.05, -0.60, 0.0),  # 3
        ("C", -1.40, -0.95, 0.0),  # 4
        ("C", -2.40, -0.10, 0.0),  # 5
        ("N", 0.85, -1.65, 0.0),   # 6
        ("C", 2.05, -1.10, 0.0),   # 7
        ("N", 1.95, 0.25, 0.0),    # 8
        ("O", -3.62, -0.40, 0.0),  # 9  (C5=O)
        ("O", -0.45, 2.78, 0.0),   # 10 (C1=O)
        ("C", -3.10, 1.95, 0.0),   # 11 N-CH3
        ("C", 0.40, -2.99, 0.0),   # 12 N-CH3
        ("C", 2.95, 1.05, 0.0),    # 13 N-CH3
    ]
    bonds = [
        (0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 0),  # six-membered ring
        (3, 6), (6, 7), (7, 8), (8, 2),                  # five-membered ring
        (5, 9), (1, 10),                                 # carbonyls
        (0, 11), (6, 12), (8, 13),                       # methyls
    ]
    return _mol("Caffeine (C₈H₁₀N₄O₂)", atoms, bonds)


_BUILDERS = {
    "water": _water,
    "methane": _methane,
    "ammonia": _ammonia,
    "benzene": _benzene,
    "ethanol": _ethanol,
    "paracetamol": _paracetamol,
    "caffeine": _caffeine,
}

MOLECULES = sorted(_BUILDERS)


def get_molecule(name):
    """Build a Molecule by name (case-insensitive)."""
    key = (name or "").lower()
    if key not in _BUILDERS:
        raise ValueError(
            f"Unknown molecule '{name}'. Available: {', '.join(MOLECULES)}"
        )
    return _BUILDERS[key]()
