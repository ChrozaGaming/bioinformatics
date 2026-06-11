#!/usr/bin/env python3
"""BioMol3D entry point.

Run without arguments to generate a small demo gallery (DNA helix + caffeine),
or pass CLI arguments to drive the tool directly:

    python main.py dna --length 30 --theme synthwave --mode build
    python main.py molecule --name caffeine

See `python main.py --help` for all options.
"""

import sys

from biomol3d.cli import main as cli_main
from biomol3d import DNAHelix, get_molecule, render_animation


def demo():
    print("BioMol3D demo — generating sample animations into ./examples/\n")

    print("[1/2] DNA double helix (neon, build-up)…")
    helix = DNAHelix("ATGCGCTAGCTAGCGGATCCAAGCTT")
    render_animation(
        helix, "examples/dna_helix.gif",
        theme="neon", frames=90, fps=30, mode="build",
        title="DNA Double Helix", subtitle=helix.describe(),
    )
    print("  -> examples/dna_helix.gif")

    print("[2/2] Caffeine molecule (synthwave, spin)…")
    caf = get_molecule("caffeine")
    render_animation(
        caf, "examples/caffeine.gif",
        theme="synthwave", frames=90, fps=30, mode="spin",
        title=caf.name, subtitle=caf.describe(),
    )
    print("  -> examples/caffeine.gif")
    print("\nDone. Open the GIFs in ./examples/")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        raise SystemExit(cli_main())
    demo()
